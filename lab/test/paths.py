"""Exercise every mission leg using the live Nav2 planner. No motion commands."""
import csv
import math
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mission import rclpy,Node,ActionClient,ComputePathToPose,SITE,OFFSET,pose,GoalStatus


def routes():
    for i,job in enumerate(SITE["jobs"]):
        current=SITE["stops"]["dock"]
        for stop in [*job,"dock"]:
            target=SITE["stops"][stop]
            if target[0]!=current[0]:
                first=[current[0],*SITE["lobby"]]
                cabin=[current[0],*SITE["car"]]
                yield i,"lobby",current,first
                yield i,"enter",first,cabin
                current=[target[0],*SITE["lobby"]]
                yield i,"exit",[target[0],*SITE["car"]],current
            yield i,stop,current,target
            current=target


def stamped(st):
    floor,x,y=st
    return pose(x+OFFSET*(floor-1),y,0.)


def wait(node,task):
    rclpy.spin_until_future_complete(node,task,timeout_sec=12.)
    assert task.done(),"Timed out"
    return task.result()


def main():
    rclpy.init()
    node=Node("aric_path_audit")
    client=ActionClient(node,ComputePathToPose,"compute_path_to_pose")
    assert client.wait_for_server(timeout_sec=20.)
    output=csv.writer(sys.stdout)
    output.writerow(["route","goal","floor","poses","meters","end_error_m"])
    count=0
    for i,name,start,end in routes():
        g=ComputePathToPose.Goal()
        g.planner_id="GridBased";g.use_start=True;g.start=stamped(start);g.goal=stamped(end)
        result=wait(node,wait(node,client.send_goal_async(g)).get_result_async())
        assert result.status==GoalStatus.STATUS_SUCCEEDED,(i,name,start,end)
        pts=[(p.pose.position.x,p.pose.position.y) for p in result.result.path.poses]
        assert pts and all((x<39)==(start[0]==1) for x,y in pts)
        err=math.dist(pts[-1],(g.goal.pose.position.x,g.goal.pose.position.y))
        assert err<.2
        output.writerow([i,name,start[0],len(pts),round(sum(math.dist(a,b) for a,b in zip(pts,pts[1:])),3),round(err,3)])
        count+=1
    assert count==42
    node.destroy_node();rclpy.shutdown()


if __name__=="__main__":main()
