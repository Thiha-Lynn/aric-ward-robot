"""Source of geometry for Gazebo, Nav2 and the browser. SI, map y points up."""
from pathlib import Path
import json
import math
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"ros"
OFFSET=40
STOPS={"dock":[1,4,15],"pharmacy":[1,9,6],"opd":[1,15,15],"lab":[1,21,6],"store":[1,26,15],
       "ward":[2,9,6],"wardB":[2,15,15],"nurses":[2,21,6],"care":[2,26,15]}
JOBS=[["pharmacy","ward"],["opd","lab"],["store","nurses"],["wardB","lab"],["pharmacy","opd"],["nurses","care"]]
CAR=[31,4.5]
LOBBY=[31,8]
def geometry():
    boxes=[]
    def add(kind,x,y,w,d,h=1.65,z=0):
        boxes.append(dict(kind=kind,x=x,y=y,w=w,d=d,h=h,z=z))
    for y in (1,18.7):
        add("wall",19,y,36,.16)
    for x in (1,37):
        add("wall",x,9.85,.16,17.7)
    for y,doors in [(6.58,[9,21,31]), (14.42,[4,15,26])]:
        a=1
        for x in doors:
            b=x-.95
            add("wall",(a+b)/2,y,b-a,.16)
            a=x+.95
        add("wall",(a+37)/2,y,37-a,.16)
    for x in [14,27.3,34.6]:
        add("wall",x,3.79,.16,5.58)
    for x in [8,18.9,30.8]:
        add("wall",x,16.56,.16,4.28)
    for x in [29.5,32.5]:
        add("lift",x,4.84,.14,3.4,2.15)
    add("lift",31,3.14,3.14,.15,2.15)
    for a,b in [(5.5,13.42),(16.5,24.33),(27.67,32.42)]:
        add("seats",(a+b)/2,10.4,b-a,1.7,.94)
    for x,y in [(3,3.8),(11.8,3.8),(16,3.8),(24.8,3.8),(10.2,16.55),(17.3,16.55),(21.5,16.55),(28.4,16.55)]:
        add("unit",x,y,1.2,2.2,1.0)
    for x,y in [(6.6,2.2),(20.5,2.2),(13.5,17.85),(25.5,17.85)]:
        add("counter",x,y,4,.85,1.15)
    for x,y in [(1.9,7.35),(36.1,7.35),(1.9,13.6),(36.1,13.6),(13.2,1.8),(26.3,1.8)]:
        add("plant",x,y,.62,.62,1.15)
    add("charger",4,16.3,1,.55,.82)
    return boxes

def tag(parent,kind,value=None,**attributes):
    e=ET.SubElement(parent,kind,**attributes)
    if value is not None:
        e.text=str(value)
    return e

def plugin(parent,key,ident,entries):
    e=tag(parent,"plugin",filename=f"gz-sim-{key}-system",name=f"gz::sim::systems::{ident}")
    for k,v in entries:
        tag(e,k,v)
    return e

def geom(link,name,pose,size,color,shape="box",visual=True,collision=True):
    for kind,enabled in [("collision",collision),("visual",visual)]:
        if not enabled: continue
        e=tag(link,kind,name=name+"_"+kind)
        tag(e,"pose",pose)
        g=tag(tag(e,"geometry"),shape)
        if shape=="box": tag(g,"size"," ".join(map(str,size)))
        else:
            tag(g,"radius",size[0]);tag(g,"length",size[1])
        if kind=="visual":
            mat=tag(e,"material")
            for field in ("ambient","diffuse"):tag(mat,field,color+" 1")
        elif shape=="cylinder":
            ode=tag(tag(tag(e,"surface"),"friction"),"ode")
            tag(ode,"mu",.42);tag(ode,"mu2",.42)

def inertial(link,m,ix,iy,iz,z=0):
    e=tag(link,"inertial");tag(e,"mass",m);tag(e,"pose",f"0 0 {z} 0 0 0")
    I=tag(e,"inertia")
    for key,val in zip(("ixx","iyy","izz"),(ix,iy,iz)):tag(I,key,val)

def robot(world):
    bot=tag(world,"model",name="aric")
    tag(bot,"pose","4 -15 .111 0 0 1.570796327")
    body=tag(bot,"link",name="body")
    inertial(body,19.0,1,1.12,.78,.2)
    geom(body,"base","0 0 .046 0 0 0",[.6,.334,.12],".09 .18 .21")
    geom(body,"bumper","0 0 .137 0 0 0",[.60,.45,.036],".1 .3 .29")
    geom(body,"cargo","0 0 .36 0 0 0",[.534,.39,.4],".94 .96 .99")
    geom(body,"screen","-.28 0 .437 0 0 0",[.03,.184,.128],".08 .16 .2")
    geom(body,"lidar",".175 0 .64 0 0 0",[.055,.064],".06 .12 .15","cylinder")
    # A 360-degree rail-height scanner, level forward fan and downward trip line.
    for name,topic,position,samples,halfangle,max_range in [
        ("laser","/scan",".175 0 .68 0 0 0",3601,math.pi,12),
        ("low","/scan_low",".305 0 .01 0 0 0",361,1.45,3.5),
        ("down","/scan_down",".305 0 .005 0 .104719755 0",181,.58,2.4)]:
        sensor=tag(body,"sensor",name=name,type="gpu_lidar")
        tag(sensor,"pose",position);tag(sensor,"topic",topic)
        tag(sensor,"gz_frame_id",name);tag(sensor,"update_rate",20 if name=="down" else 10);tag(sensor,"always_on","true")
        lidar=tag(sensor,"lidar")
        hor=tag(tag(lidar,"scan"),"horizontal")
        for k,v in [("samples",samples),("resolution",1),("min_angle",-halfangle),("max_angle",halfangle)]:tag(hor,k,v)
        rng=tag(lidar,"range")
        for k,v in [("min",.07),("max",max_range),("resolution",.005)]:tag(rng,k,v)
    wheels=[]
    for i,x in enumerate([.14,-.14]):
        for side,y in [("left",.199),("right",-.199)]:
            name=f"{side}{i}"
            link=tag(bot,"link",name=name)
            tag(link,"pose",f"{x} {y} 0 0 0 0");inertial(link,2,.00644,.0121,.00644)
            geom(link,"tire","0 0 0 1.570796327 0 0",[.11,.048],".07 .11 .14","cylinder")
            joint=tag(bot,"joint",name=name+"_axle",type="revolute")
            tag(joint,"parent","body");tag(joint,"child",name)
            axis=tag(joint,"axis");tag(axis,"xyz","0 1 0")
            wheels.append((side+"_joint",name+"_axle"))
    plugin(bot,"diff-drive","DiffDrive",wheels+[
        ("wheel_separation",.398),("wheel_radius",.11),("topic","/drive"),
        ("odom_topic","/wheel_odom"),("tf_topic","/wheel_tf"),("odom_publish_frequency",30),
        ("max_linear_velocity",.55),("max_angular_velocity",1.4),
        ("max_linear_acceleration",.55),("max_angular_acceleration",1.9)])
    plugin(bot,"odometry-publisher","OdometryPublisher",[
        ("odom_frame","map"),("robot_base_frame","base_link"),("odom_topic","/truth"),
        ("odom_publish_frequency",30),("dimensions",3)])
    return bot

def generate():
    scene={"offset":OFFSET,"boxes":geometry(),"stops":STOPS,"jobs":JOBS,"car":CAR,"lobby":LOBBY}
    (ROOT/"scene.json").write_text(json.dumps(scene,indent=1)+"\n")
    sdf=ET.Element("sdf",version="1.9")
    world=tag(sdf,"world",name="ward")
    physics=tag(world,"physics",name="ward_step",type="ignored")
    tag(physics,"max_step_size",.002);tag(physics,"real_time_factor",1)
    for key,ident in [("physics","Physics"),("user-commands","UserCommands"),("scene-broadcaster","SceneBroadcaster")]:
        plugin(world,key,ident,[])
    plugin(world,"sensors","Sensors",[("render_engine","ogre2")])
    light=tag(world,"light",name="sun",type="directional")
    tag(light,"direction","-.5 .2 -1");tag(light,"diffuse",".92 .92 .92 1")
    site=tag(world,"model",name="hospital")
    tag(site,"static","true");link=tag(site,"link",name="site")
    geom(link,"floor","39 -10 -.1 0 0 0",[80,20,.2],".87 .9 .92")
    res=.05;w=1600;h=400
    pixels=bytearray([0])*(w*h)
    def rect(x,y,a,b,col):
        x1=round((x+1-a/2)/res);x2=round((x+1+a/2)/res)
        for row in range(round((y-b/2)/res),round((y+b/2)/res)):
            pixels[row*w+x1:row*w+x2]=bytes([col])*(x2-x1)
    for f in range(2):
        rect(19+f*OFFSET,9.85,36,17.7,254)
        for i,b in enumerate(scene["boxes"]):
            x=b["x"]+f*OFFSET;y=b["y"]
            rect(x,y,b["w"],b["d"],0)
            color={"wall":".76 .85 .9","lift":".34 .43 .52","plant":".2 .52 .3","seats":".24 .52 .67"}.get(b["kind"],".19 .65 .6")
            geom(link,f"L{f+1}_{i}",f"{x} {-y} {b['z']+b['h']/2} 0 0 0",[b["w"],b["d"],b["h"]],color)
    robot(world)
    ET.indent(sdf)
    (OUT/"ward.sdf").write_text(ET.tostring(sdf,encoding="unicode"))
    (OUT/"ward.pgm").write_bytes(f"P5\n{w} {h}\n255\n".encode()+pixels)
    (OUT/"ward.yaml").write_text("image: ward.pgm\nresolution: 0.05\norigin: [-1.0, -20.0, 0.0]\nnegate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.196\nmode: trinary\n")
if __name__=="__main__":generate()
