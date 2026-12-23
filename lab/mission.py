"""Simulated mission executive. Uses Nav2 planner + controller actions in Gazebo only."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json
import math
from pathlib import Path
import queue
import subprocess
import threading
import time
from uuid import uuid4

import rclpy
from floor_scan import profile, MIN_RISE
from rclpy.node import Node
from rclpy.action import ActionClient
from rclpy.clock import Clock,ClockType
from rclpy.qos import qos_profile_sensor_data
from action_msgs.msg import GoalStatus
from geometry_msgs.msg import PoseStamped,TransformStamped,Twist
from nav_msgs.msg import Odometry
from nav2_msgs.action import ComputePathToPose,FollowPath
from sensor_msgs.msg import LaserScan
from tf2_ros import TransformBroadcaster,StaticTransformBroadcaster
from elevator import FAULTS,LiftError,post,validate

ROOT=Path(__file__).resolve().parent
SITE=json.loads((ROOT/"scene.json").read_text())
BIN=ROOT.parent/"ARIC-3D.html"
OFFSET=SITE["offset"]
DRIVING=("drive","enter","exit")
CROSS=("call","enter","ride","exit")
def pose(x,y,yaw):
    p=PoseStamped()
    p.header.frame_id="map"
    p.pose.position.x=float(x);p.pose.position.y=float(-y)
    p.pose.orientation.z=math.sin(yaw/2);p.pose.orientation.w=math.cos(yaw/2)
    return p

def place_robot(x,y,yaw):
    # Simulation transfer only. Caller must confirm the new pose from Gazebo.
    cmd=f'name: "aric", position: {{ x: {x}, y: {-y}, z: 0.111 }}, orientation: {{ z: {math.sin(yaw/2)}, w: {math.cos(yaw/2)} }}'
    res=subprocess.run(["gz","service","-s","/world/ward/set_pose","--reqtype","gz.msgs.Pose",
                        "--reptype","gz.msgs.Boolean","--timeout","2500","--req",cmd],
                        capture_output=True,text=True,timeout=6)
    if res.returncode or "true" not in res.stdout.lower():
        raise RuntimeError("Gazebo transfer rejected "+res.stderr[:100])

class Mission(Node):
    def __init__(self):
        super().__init__("aric_ward")
        self.q=queue.Queue()
        self.snapshot={}
        self.tf=TransformBroadcaster(self)
        self.static=StaticTransformBroadcaster(self)
        self.pub=self.create_publisher(Twist,"/drive",10)
        self.odom=self.create_publisher(Odometry,"/odom",10)
        self.create_subscription(Odometry,"/truth",self.truth,qos_profile_sensor_data)
        self.create_subscription(LaserScan,"/scan",self.laser,qos_profile_sensor_data)
        self.low_at=0.;self.down_at=0.;self.profile_max=0.;self.low_min=None;self.low_scan=None;self.down_scan=None
        self.create_subscription(LaserScan,"/scan_low",self.low,qos_profile_sensor_data)
        self.create_subscription(LaserScan,"/scan_down",self.down,qos_profile_sensor_data)
        self.create_subscription(Twist,"/cmd_vel",self.velocity,10)
        self.planner=ActionClient(self,ComputePathToPose,"compute_path_to_pose")
        self.controller=ActionClient(self,FollowPath,"follow_path")
        self.raw=Twist();self.raw_at=0.
        self.scan_at=0.;self.pos_at=0.;self.range_min=None
        self.x=4.;self.y=15.;self.yaw=math.pi/2;self.speed=0.;self.scan=[]
        self.auto=True;self.index=0;self.epoch=0;self.active=None
        self.transaction=None
        self.reset_fields()
        self.phase="boot"
        self.static.sendTransform([self.frame("map","odom"),self.frame("base_link","laser",.175,0,.790),
                                  self.frame("base_link","low",.305,0,.12)])
        self.timer=self.create_timer(.05,self.loop,clock=Clock(clock_type=ClockType.STEADY_TIME))
        self.publish_state()
    def reset_fields(self):
        self.leg="pickup";self.book=None;self.latest=None;self.expected=1
        self.faults={k:False for k in sorted(FAULTS|{"hot","person"})}
        self.alert=self.stop=self.hold="";self.lift="Standby";self.events=[]
        self.total=0.;self.start=None;self.elapsed=0.;self.receipt=None;self.temp=None
        self.samples=[];self.locked=True;self.loaded=False;self.tries=0
        self.path=[];self.goal=None;self.last_api=0;self.seq=0;self.nplans=0;self.transfers=0
        self.last_temp=0.;self.last_auto=0.;self.drive_gate=False
        self.after_transfer=None;self.info="Waiting for Nav2, pose and scan"
    def frame(self,a,b,x=0.,y=0.,z=0.):
        t=TransformStamped()
        t.header.stamp=self.get_clock().now().to_msg()
        t.header.frame_id=a;t.child_frame_id=b
        t.transform.translation.x=float(x);t.transform.translation.y=float(y);t.transform.translation.z=float(z)
        t.transform.rotation.w=1.
        return t
    def now(self):
        return self.get_clock().now().nanoseconds/1e9
    @property
    def floor(self):
        return 1 if self.x<39 else 2
    @property
    def origin(self):
        return OFFSET*(self.floor-1)
    @property
    def local(self):
        return self.x-self.origin
    @property
    def inhibited(self):
        return self.alert or self.stop or self.hold
    def event(self,msg):
        self.events.append([round(self.elapsed,2),msg])
        print(f"{self.elapsed:.2f}s L{self.floor} {self.local:.2f},{self.y:.2f}  {msg}",flush=True)
    def switch(self,phase,msg):
        self.phase=phase;self.last_auto=self.now();self.event(msg)
    def truth(self,m):
        p=m.pose.pose.position;q=m.pose.pose.orientation
        d=math.hypot(self.x-p.x,self.y+p.y)
        if d<.5 and self.start is not None and self.phase in DRIVING:self.total+=d
        self.x=p.x;self.y=-p.y;self.yaw=math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
        self.speed=math.hypot(m.twist.twist.linear.x,m.twist.twist.linear.y)
        self.pos_at=time.monotonic()
        t=self.frame("odom","base_link",p.x,p.y)
        t.transform.rotation.z=math.sin(self.yaw/2);t.transform.rotation.w=math.cos(self.yaw/2)
        self.tf.sendTransform(t)
        m.header=t.header;m.child_frame_id="base_link"
        self.odom.publish(m)
    def laser(self,m):
        useful=[d for d in m.ranges if math.isfinite(d) and d>.06]
        if not useful:return
        self.range_min=min(useful)
        self.scan_at=time.monotonic()
        self.scan=[[-self.yaw-m.angle_min-i*m.angle_increment,round(d,3)] for i,d in enumerate(m.ranges)
                   if i%20==0 and math.isfinite(d) and 0<d<=12]
    def low(self,m):
        self.low_scan=m
        r=[d for d in m.ranges if math.isfinite(d) and d>.06]
        self.low_min=min(r) if r else None
        if len(m.ranges)>=100:self.low_at=time.monotonic()
    def down(self,m):
        self.down_scan=m
        if len(m.ranges)>=100:
            self.down_at=time.monotonic()
            self.profile_max=profile(m,self.low_scan)
    def velocity(self,m):
        self.raw=m;self.raw_at=time.monotonic()
    def cancel(self):
        self.epoch+=1;self.drive_gate=False;self.raw_at=0
        self.pub.publish(Twist())
        if self.active:self.active.cancel_goal_async()
        self.active=None
    def halt(self,reason):
        if self.alert:return
        self.cancel();self.alert=reason;self.event(reason)
    def wait(self,reason):
        if self.hold==reason:return
        if reason:
            self.hold=reason;self.cancel();self.event(reason)
        else:
            self.hold="";self.event("Clearance restored")
            if self.phase in DRIVING and not self.inhibited:self.navigate(self.goal)
    def navigate(self,goal):
        self.goal=goal
        if self.inhibited:return
        self.epoch+=1;epoch=self.epoch
        self.drive_gate=False;self.path=[];self.goal_time=self.now()
        req=ComputePathToPose.Goal()
        req.goal=pose(*goal);req.planner_id="GridBased"
        req.goal.header.stamp=self.get_clock().now().to_msg()
        self.send(self.planner,req,epoch,"plan")
    def send(self,client,goal,epoch,stage):
        def accepted(future):
            try:
                handle=future.result()
                if epoch!=self.epoch:
                    if handle.accepted:handle.cancel_goal_async()
                    return
                if not handle.accepted:return self.halt("Nav2 rejected "+stage)
                self.active=handle
                if stage=="control":self.raw_at=0;self.drive_gate=True
                handle.get_result_async().add_done_callback(finished)
            except Exception as e:self.halt("Action dispatch error "+str(e))
        def finished(future):
            if epoch!=self.epoch:return
            self.active=None;self.drive_gate=False;self.pub.publish(Twist())
            try:
                result=future.result()
                if result.status!=GoalStatus.STATUS_SUCCEEDED:
                    return self.halt(f"Nav2 {stage} failed ({result.status})")
                if stage=="plan":
                    path=result.result.path
                    if not path.poses:return self.halt("Empty path")
                    self.nplans+=1
                    self.path=[{"x":p.pose.position.x-self.origin,"y":-p.pose.position.y} for p in path.poses]
                    req=FollowPath.Goal();req.path=path;req.controller_id="FollowPath";req.goal_checker_id="goal"
                    self.send(self.controller,req,epoch,"control")
                else:
                    self.path=[]
                    if math.hypot(self.goal[0]-self.x,self.goal[1]-self.y)>.24:return self.halt("Pose disagrees with arrival")
                    if not self.inhibited:self.arrived()
            except Exception as e:self.halt(str(e))
        client.send_goal_async(goal).add_done_callback(accepted)
    def start_leg(self):
        target=dict(zip(["pickup","delivery"],SITE["jobs"][self.index])).get(self.leg,"dock")
        f,x,y=SITE["stops"][target]
        self.target_floor=f
        if f!=self.floor:x,y=SITE["lobby"]
        names={"ward":"Ward A","wardB":"Ward B","nurses":"Nurses’ station","opd":"OPD clinic","lab":"laboratory","care":"treatment"}
        self.switch("drive","To "+(names.get(target,target) if f==self.floor else "lift lobby"))
        self.navigate((x+self.origin,y,math.pi/2 if y<10 else -math.pi/2))
    def arrived(self):
        if self.phase=="enter":
            post("boarded",self.book)
            self.switch("ride","Boarded · awaiting verified landing")
            self.latest=None;self.lift="Moving";self.since=time.monotonic()
        elif self.phase=="exit":
            post("release",self.book);self.book=None;self.lift="Standby"
            self.event("Clear of sill · trip released");self.start_leg()
        elif self.floor!=self.target_floor:
            req={"from":self.floor,"to":self.target_floor,"request":uuid4().hex}
            self.book=post("reserve",req)
            if (self.book.get("fixture") is not self.faults["fixture"]) or not all(self.book.get(k)==v for k,v in req.items()) or self.book.get("car")!="A" or not self.book.get("trip"):
                return self.halt("Bad assignment")
            self.since=time.monotonic();self.seq=0;self.last_api=0
            self.switch("call","Reserved lift A")
        elif self.leg=="pickup":
            self.locked=False;self.switch("load","At pickup")
        elif self.leg=="delivery":self.switch("receive","At receiver · locked")
        else:self.switch("complete","Returned to dock")
    def transfer(self,x,y,yaw,after):
        if self.transaction:return
        self.cancel()
        self.after_transfer=after;self.expected=(x,y);self.move_started=time.monotonic()
        def send():
            try:
                place_robot(x,y,yaw)
                self.q.put(("placed",{}))
            except Exception as e:self.q.put(("failed",{"reason":str(e)}))
        self.transaction="sending"
        threading.Thread(target=send,daemon=True).start()
    def lift_tick(self,t):
        if t-self.since>180:raise LiftError("Lift deadline exceeded")
        if t-self.last_api<.12:return
        self.last_api=t
        s=post("state",self.book)
        pickup=self.phase in ("call","enter")
        floor=self.book["from" if pickup else "to"]
        reason=validate(self.book,s,floor,"pickup" if pickup else "ride",self.seq,time.monotonic())
        self.seq=s["seq"];self.latest=s;self.lift=reason
        if self.phase in ("enter","exit"):
            if reason!="Clear" or self.floor!=floor:raise LiftError("Threshold clearance lost")
            return
        if reason!="Clear":
            self.wait("" if reason=="Moving" else reason)
            return
        self.wait("")
        if self.phase=="call":
            if self.floor!=floor or math.hypot(self.local-31,self.y-8)>.26:
                raise LiftError("Not at assigned lobby")
            if self.faults["fixture"]:self.event("20 mm lab fixture · simulated clearance")
            self.switch("enter","Door held · entering")
            self.navigate((31+self.origin,4.5,math.pi/2))
        elif self.phase=="ride":
            if self.floor!=floor:
                self.transfer(31+(floor-1)*OFFSET,4.5,math.pi/2,"exit")
            else:
                if math.hypot(self.local-31,self.y-4.5)>.26:raise LiftError("Cabin position mismatch")
                self.switch("exit","Verified L"+str(floor)+" · exiting")
                self.navigate((31+self.origin,8,-math.pi/2))
    def action(self,c,a):
        if c=="failed":
            self.transaction=None;return self.halt(a["reason"])
        if c=="placed":
            self.placed_at=time.monotonic();self.transaction="verifying";return
        if c=="stop":
            self.stop="estop";self.cancel();self.event("Operator stop");return
        if c=="reset" and not self.transaction:
            self.cancel();self.reset_fields();self.phase="reset"
            post("reset");self.transfer(4,15,math.pi/2,"ready");return
        if c=="auto":self.auto=a.get("on") is True;return
        if c=="select" and self.phase in ("ready","complete") and not self.stop:
            i=a["index"]
            if type(i) is int and 0<=i<len(SITE["jobs"]):
                self.index=i
                if self.phase=="complete":self.action("reset",{})
            return
        if c=="fault" and a["key"] in self.faults:
            k=a["key"];v=a["on"] is True
            if k=="fixture" and self.phase!="ready":return
            if k in FAULTS:post("fault",{"key":k,"on":v})
            self.faults[k]=v;self.event(k+(" on" if v else " off"))
            if k=="hot" and v and self.loaded and self.temp is not None:
                self.temp=10.;self.samples.append([self.elapsed,10.]);self.halt("quarantine")
            return
        if c=="clear":
            for k in self.faults:
                if self.faults[k]:self.action("fault",{"key":k,"on":False})
            return
        if self.alert:return
        if c=="rearm" and self.stop=="estop":
            self.stop="rearmed";self.event("Reset · resume required");return
        if c=="resume" and self.stop=="rearmed":
            self.stop="";self.event("Resumed")
            if self.phase in DRIVING:self.navigate(self.goal)
            return
        if self.inhibited:return
        if c=="dispatch" and self.phase=="ready":
            self.start=self.now();self.start_leg()
        elif c=="load" and self.phase=="load":
            self.locked=True;self.loaded=True;self.leg="delivery";self.event("Sealed · demo sender")
            if self.index in (1,3):
                self.temp=4.2;self.cold_start=self.now()
                if self.faults["hot"]:self.temp=10.;return self.halt("quarantine")
            self.start_leg()
        elif c=="receive" and self.phase=="receive" and self.loaded:
            if a.get("pin")!="0423":
                self.tries+=1;self.event("PIN rejected")
                if self.tries>=3:self.halt("locked_out")
                return
            self.loaded=False;self.locked=False;self.receipt=self.elapsed;self.switch("close","Verified · demo receiver")
        elif c=="close" and self.phase=="close":
            self.locked=True;self.leg="return";self.start_leg()
    def logic(self):
        t=time.monotonic()
        while not self.q.empty():self.action(*self.q.get())
        if self.start is not None and self.phase!="complete" and not self.alert:self.elapsed=max(0,self.now()-self.start)
        if self.alert:return
        if self.temp is not None and self.loaded:
            self.temp=22-17.8*math.exp(-.00008*(self.now()-self.cold_start))
            if self.now()-self.last_temp>=1:
                self.samples.append([round(self.elapsed,2),round(self.temp,3)]);self.last_temp=self.now()
            if not 2<=self.temp<=8:return self.halt("quarantine")
        healthy=t-min(self.scan_at,self.low_at,self.down_at)<2 and t-self.pos_at<1 and self.now()>0
        if self.transaction:
            if t-self.move_started>10:self.transaction=None;return self.halt("Unverified Gazebo transfer")
            if self.transaction=="verifying" and healthy and math.hypot(self.x-self.expected[0],self.y-self.expected[1])<.22 and t-self.move_started>.85 and min(self.scan_at,self.low_at,self.down_at)>self.placed_at and self.pos_at>self.placed_at:
                self.transaction=None
                if self.after_transfer=="ready":self.phase="boot"
                else:self.transfers+=1;self.event("Gazebo landing confirmed")
            return
        if self.phase=="boot":
            if healthy and self.planner.server_is_ready() and self.controller.server_is_ready():
                self.info="";self.switch("ready","ROS and Gazebo connected")
            return
        if self.phase=="ready" and not healthy:
            self.phase="boot";self.info="Waiting for fresh Gazebo data"
        if self.phase in ("boot","ready","complete"):return
        if not healthy:return self.halt("Lost Gazebo scan or pose")
        if self.stop:return
        if self.phase in DRIVING and self.drive_gate and self.raw.linear.x>.02:
            # Level-floor fixture only. A transverse rise ahead outside the qualified
            # envelope latches a halt. Known walls further ahead are handled by Nav2.
            if self.profile_max>=MIN_RISE:return self.halt("Unsupported floor rise")
        if self.phase in CROSS:
            if self.faults["person"]:return self.halt("Pedestrian at lift")
            self.lift_tick(t)
        elif self.phase=="drive":
            self.wait("person" if self.faults["person"] else "")
        if self.phase in DRIVING and not self.hold and self.now()-self.goal_time>260:
            return self.halt("Navigation timed out")
        if self.auto and self.phase in ("load","receive","close") and self.now()-self.last_auto>=2:
            self.action(self.phase,{"pin":"0423"})
    def fan(self,m):
        if m is None:return []
        return [[round(-self.yaw-m.angle_min-i*m.angle_increment,4),round(d,3)]
            for i,d in enumerate(m.ranges) if i%6==0 and math.isfinite(d) and d>.05]
    def publish_state(self):
        self.snapshot=dict(backend="Nav2 · Gazebo",sensor="Three simulated LiDAR planes",phase=self.phase,leg=self.leg,index=self.index,
            x=self.local,y=self.y,yaw=-self.yaw,floor=self.floor,locked=self.locked,loaded=self.loaded,total=self.total,
            speed=self.speed,alert=self.alert,stop=self.stop,hold=self.hold,lift=self.lift,auto=self.auto,temp=self.temp,
            events=self.events.copy(),path=self.path[::2],scan=self.scan,elapsed=self.elapsed,info=self.info,
            receipt=self.receipt,faults=self.faults.copy(),plans=self.nplans,transfers=self.transfers,
            near_fan=self.fan(self.low_scan),down_fan=self.fan(self.down_scan),nearest=self.range_min,low_min=self.low_min,profile=self.profile_max,sim_time=self.now(),samples=self.samples.copy())
    def loop(self):
        try:self.logic()
        except Exception as e:self.halt(str(e))
        m=Twist()
        if (self.drive_gate and self.locked and self.phase in DRIVING and not self.inhibited and
            time.monotonic()-self.raw_at<.45 and not self.transaction):
            v=.2 if self.phase in ("enter","exit") else .55
            m.linear.x=max(-v,min(v,self.raw.linear.x))
            m.angular.z=max(-1.35,min(1.35,self.raw.angular.z))
        self.pub.publish(m)
        self.publish_state()

class HTTP(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def answer(self,content,kind="application/json",code=200):
        self.send_response(code);self.send_header("Content-Type",kind);self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(content)));self.end_headers()
        try:self.wfile.write(content)
        except BrokenPipeError:pass
    def do_GET(self):
        if self.path=="/api/state":self.answer(json.dumps(self.server.node.snapshot,allow_nan=False).encode())
        elif self.path in ("/","/?preview"):self.answer(BIN.read_bytes(),"text/html; charset=utf-8")
        elif self.path=="/ARIC-Hardware.html":self.answer((ROOT.parent/"ARIC-Hardware.html").read_bytes(),"text/html; charset=utf-8")
        elif self.path=="/favicon.ico":self.answer(b"","image/png",204)
        else:self.send_error(404)
    def do_POST(self):
        if self.path!="/api/action" or self.headers.get("Content-Type")!="application/json":
            return self.send_error(400)
        try:
            n=int(self.headers.get("Content-Length",0))
            if not 0<n<=1024:raise ValueError()
            a=json.loads(self.rfile.read(n))
            c=a.pop("command")
            if c not in ("dispatch","reset","auto","select","stop","rearm","resume","load","receive","close","fault","clear"):
                raise ValueError()
            self.server.node.q.put((c,a));self.do_state()
        except (ValueError,TypeError,KeyError,AttributeError):self.send_error(400)
    def do_state(self):
        self.answer(json.dumps(self.server.node.snapshot,allow_nan=False).encode())

if __name__=="__main__":
    rclpy.init()
    node=Mission()
    http=ThreadingHTTPServer(("0.0.0.0",8770),HTTP);http.node=node
    threading.Thread(target=http.serve_forever,daemon=True).start()
    try:rclpy.spin(node)
    finally:
        http.shutdown();node.destroy_node()
