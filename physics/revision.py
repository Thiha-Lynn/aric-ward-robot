"""Rev B simulation fixture, independent of the original two-wheel baseline."""
from check import ROOT, ET, mj, math, write, itertools, tilt, TRACK, add_map
import numpy as np

RADIUS=.11

def design():
    xml=ET.parse(ROOT/"physics"/"ward.xml")
    body=xml.find(".//body[@name='robot']")
    body.set("pos","0 0 .1105")
    xml.find(".//default[@class='drive']/geom").set("size",".11 .024")
    body.find("geom[@name='lidar']").set("pos",".175 0 .64")
    body.find("geom[@name='bumper']").set("pos","0 0 .137")
    body.find("geom[@name='screen']").set("pos","-.28 0 .437")
    body.find("geom[@name='screen']").set("euler","0 0 0")
    for name in ("nose","tail"):
        body.remove(body.find(f"geom[@name='{name}']"))
    for item in list(body.findall("body")):
        body.remove(item)
    actuator=xml.find("actuator")
    actuator.clear()
    for index,x in enumerate([.14,-.14]):
        for letter,y in [('L',.199),('R',-.199)]:
            name=letter+str(index)
            tyre=ET.SubElement(body,"body",name=name,pos=f"{x} {y} 0")
            ET.SubElement(tyre,"joint",name=name,**{"class":"drive"})
            ET.SubElement(tyre,"geom",name="wheel"+name,**{"class":"drive"})
            ET.SubElement(actuator,"velocity",name="motor"+name,joint=name,kv="3",forcerange="-6 6",ctrlrange="-8 8")
    return xml

def model(mass=2,mu=.6,h=0,layout=False):
    xml=design()
    xml.find(".//geom[@name='cargo']").set("mass",str(mass))
    xml.find(".//default[@class='drive']/geom").set("friction",f"{mu} .003 .0001")
    world=xml.find("worldbody")
    if h:
        z=h/2000
        ET.SubElement(world,"geom",name="sill",type="box",pos=f"1.54 0 {z}",size=f".04 1 {z}")
    if layout:
        add_map(world)
    return mj.MjModel.from_xml_string(ET.tostring(xml.getroot(),encoding="unicode"))

def drive(d,v,w=0):
    d.ctrl[:]=[(v-w*TRACK/2)/RADIUS,(v+w*TRACK/2)/RADIUS]*2

def test(m,v=.2,turn=False):
    d=mj.MjData(m)
    mj.mj_step(m,d,nstep=250)
    start_contacts=len(set(m.geom(i).name for c in d.contact for i in c.geom if m.geom(i).name.startswith('wheel')))
    peak=0
    for i in range(400 if turn else round(300/v)):
        drive(d,0 if turn else min(v,i*.0045),1.1 if turn else 0)
        mj.mj_step(m,d,nstep=5)
        peak=max(peak,tilt(d))
    return start_contacts,round(float(d.qpos[0]),4),round(math.atan2(d.xmat[1,3],d.xmat[1,0]),4),round(peak,3)


def stops(m,v,delay):
    d=mj.MjData(m)
    mj.mj_step(m,d,nstep=250)
    for i in range(250):
        drive(d,min(v,i*.0045));mj.mj_step(m,d,nstep=5)
    start=d.qpos[0]
    actual=d.qvel[0]
    x=start
    for i in range(250):
        if i*.01>=delay:drive(d,0)
        mj.mj_step(m,d,nstep=5)
        x=max(x,d.qpos[0])
    return round(float(actual),4),round(float(x-start),4),round(float(d.qvel[0]),4)


def sensing():
    from visibility import PROPS
    rows=[]
    for prop in PROPS+[("self","",0,0)]:
        for x in ([0] if prop[0]=="self" else [1,2,4]):
            xml=design()
            if x:
                name,kind,size,z=prop
                ET.SubElement(xml.find("worldbody"),"geom",name=name,type=kind,pos=f"{x} 0 {z}",size=size)
            m=mj.MjModel.from_xml_string(ET.tostring(xml.getroot(),encoding="unicode"))
            d=mj.MjData(m);mj.mj_forward(m,d)
            hit=np.empty(1,dtype=np.int32)
            for sensor,origin,n,span,pitch in [
                ("roof",[.175,0,.79],3601,math.pi,0),
                ("low",[.305,0,.12],361,1.45,0),
                ("down",[.305,0,.115],181,.58,math.radians(4))]:
                if not x and sensor!="roof":continue
                detected=0
                for i in range(20 if x else 1):
                    # Axisymmetric test fixtures on the centerline, vary angular sampling phase.
                    for a in np.linspace(-span,span,n)+(2*span/(n-1))*(i/20):
                        if x and abs(a)>.65:continue
                        direction=np.array([math.cos(a)*math.cos(pitch),math.sin(a),-math.sin(pitch)*math.cos(a)])
                        distance=mj.mj_ray(m,d,np.array(origin),direction,None,True,-1,hit)
                        if not x:
                            if distance>=0:detected+=1
                        elif 0<=distance<={"low":3.5,"down":2.4,"roof":12}[sensor] and m.geom(hit[0]).name==prop[0]:
                            detected+=1
                            break
                rows.append([prop[0],x,sensor,detected,20 if x else n])
    write("revB-scan.csv","prop x_m plane hits trials",rows)
    assert rows[-1][3]==0
    assert all(row[3]==20 for row in rows if row[0] in ("thin_pole","raised_rail") and row[2]=="roof")
    assert all(row[3]==20 for row in rows if row[0]=="low_case" and row[2]=="low" and row[1]<=2)
    # A cable must traverse the oblique beam before reaching the drive wheels.
    cross=[]
    for height in [10,20,24,30]:
        xml=design()
        ET.SubElement(xml.find("worldbody"),"geom",name="cable",type="box",pos=f"2 0 {height/2000}",size=f".01 .45 {height/2000}")
        m=mj.MjModel.from_xml_string(ET.tostring(xml.getroot(),encoding="unicode"))
        d=mj.MjData(m);mj.mj_forward(m,d)
        angle=math.radians(4)
        for v in [.20,.35,.55]:
            count=0
            for offset in range(20):
                for x in np.arange(.0+offset*v/200,1.7,v*.1):
                    length=mj.mj_ray(m,d,np.array([.305+x,0,.115]),np.array([math.cos(angle),0,-math.sin(angle)]),None,True,-1,hit)
                    if length>0 and m.geom(hit[0]).name=="cable" and .115-length*math.sin(angle)>.015:
                        count+=1;break
            cross.append([height,v,count,20])
    write("revB-tripline.csv","height_mm speed_mps detected approaches",cross)
    assert all(r[2]==20 for r in cross if r[0]==24)
    print("Self hits",rows[-1][3],"cable",cross,flush=True)


def main():
    xml=design()
    ET.indent(xml)
    xml.write(ROOT/"physics"/"revB.xml",encoding="unicode")
    rows=[];brakes=[];turns=[]
    for mass,mu in itertools.product([0,2,5],[.2,.45,.7]):
        m=model(mass,mu)
        turns.append([mass,mu,*test(m,turn=True)])
        for v,delay in itertools.product([.2,.35,.55],[0,.15,.35]):
            brakes.append([mass,mu,v,delay,*stops(m,v,delay)])
        for h in [2,5,10,15,20]:
            m=model(mass,mu,h)
            for v in [.15,.2,.35]:
                c,x,yaw,peak=test(m,v)
                rows.append([mass,mu,h,v,c,x,yaw,peak,x>2.1 and peak<10])
    write("revB-sills.csv","mass_kg mu sill_mm speed_mps grounded_wheels final_x_m yaw_rad peak_tilt_deg cleared",rows)
    write("revB-stops.csv","mass_kg mu target_mps delay_s approach_mps travel_m final_mps",brakes)
    write("revB-turns.csv","mass_kg mu grounded_wheels drift_x_m yaw_after_4s_rad peak_tilt_deg",turns)
    for h in [2,5,10,15,20]:
        print("Sill",h,"mm",[(v,sum(r[-1] for r in rows if r[2]==h and r[3]==v)) for v in [.15,.2,.35]],flush=True)
    print("Longest stop",max(r[-2] for r in brakes),"Minimum yaw",min(r[-2] for r in turns),flush=True)
    assert all(r[4]==4 for r in rows)
    assert all(r[-1] for r in rows if r[2]<=10 and r[3]==.20)
    assert all(abs(r[-1])<.01 for r in brakes)
    assert all(r[-2]>.2 for r in turns)
    sensing()

if __name__=="__main__":
    main()
