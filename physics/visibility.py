"""Ideal optical line-of-sight study. No device noise, material effects or safety claims."""
from check import ROOT, ET, math, mj, write
import numpy as np

# (name, geometry type, half sizes, height of center)
PROPS=[
    ("standing_proxy","box",".09 .17 .85",.85),
    ("low_case","box",".18 .16 .09",.09),
    ("raised_rail","box",".03 .33 .04",.79),
    ("low_wire","box",".01 .45 .012",.012),
    ("thin_pole","cylinder",".010 .8",.8),
]
HEIGHTS={"top":(.175,.678),"low":(.305,.12)}


def scene(prop=None, x=2., recess=False):
    xml=ET.parse(ROOT/"physics"/"ward.xml")
    if recess:
        xml.find(".//geom[@name='screen']").set("pos","-.28 0 .437")
    if prop:
        name,kind,size,z=prop
        ET.SubElement(xml.find("worldbody"),"geom",name=name,type=kind,pos=f"{x} 0 {z}",size=size)
    # Remove only the emitter housing. All other visual geometry can block a beam.
    xml.find(".//geom[@name='lidar']").set("group","5")
    m=mj.MjModel.from_xml_string(ET.tostring(xml.getroot(),encoding="unicode"))
    d=mj.MjData(m)
    mj.mj_forward(m,d)
    return m,d


def scan(world, sensor, offset=0., circle=False):
    m,d=world
    x,z=HEIGHTS[sensor]
    origin=np.array([x,0.,z])
    mask=np.array([1,1,1,1,1,0],dtype=np.uint8)
    hit=np.empty(1,dtype=np.int32)
    hits=[]
    for i in range(-180 if circle else -45,180 if circle else 46):
        a=math.radians(i+offset)
        direction=np.array([math.cos(a),math.sin(a),0.])
        dist=mj.mj_ray(m,d,origin,direction,mask,True,-1,hit)
        if 0<=dist<=8:
            hits.append(m.geom(hit[0]).name)
    return hits


def main():
    blocked=scan(scene(),"top",circle=True)
    print("Top scanner obstructed directions out of 360",len(blocked),set(blocked))
    moved=scan(scene(recess=True),"top",circle=True)
    print("Rear face screen layout",len(moved),"obstructions")
    write("screen.csv","layout blocked_directions scanned_directions",[["raised",len(blocked),360],["rear_face",len(moved),360]])
    assert not moved
    rows=[]
    for prop in PROPS:
        for x in [1,2,4]:
            world=scene(prop,x)
            for sensor in HEIGHTS:
                hits=[scan(world,sensor,i/20).count(prop[0]) for i in range(20)]
                rows.append([prop[0],x,sensor,sum(n>0 for n in hits),20,max(hits)])
    write("visibility.csv","prop center_x_m scanner offsets_with_hit offsets_tested max_rays_on_prop",rows)
    for r in rows:
        if r[1]==2:
            print(*r)
    assert "screen" in blocked
    assert all(row[3]==20 for row in rows if row[0]=="standing_proxy")
    assert all(row[3]==0 for row in rows if row[0] in ("low_wire","raised_rail"))
    assert all(row[3]==0 for row in rows if row[0]=="low_case" and row[2]=="top")


if __name__=="__main__":
    main()
