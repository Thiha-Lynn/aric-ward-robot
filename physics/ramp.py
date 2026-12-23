"""Reversible bench mock-up of a beveled raised strip. No lift hardware changes."""
from revision import design, mj, ET, test, write, itertools, math

rows=[]
for mass,mu,height in itertools.product([0,2,5],[.2,.45,.7],[15,20]):
    xml=design()
    xml.find(".//geom[@name='cargo']").set("mass",str(mass))
    xml.find(".//default[@class='drive']/geom").set("friction",f"{mu} .003 .0001")
    world=xml.find("worldbody")
    z=height/1000
    ET.SubElement(world,"geom",type="box",pos=f"1.54 0 {z/2}",size=f".04 1 {z/2}")
    for sign in [-1,1]:
        angle=sign*math.atan(.1)
        # Align ramp top surface with the upper edge of the strip.
        x=1.54+sign*(.04+z*5)-.005*math.sin(angle)
        y=z/2-.005*math.cos(angle)
        length=math.hypot(z,z*10)
        ET.SubElement(world,"geom",type="box",pos=f"{x} 0 {y}",
                      size=f"{length/2} 1 .005",euler=f"0 {angle} 0")
    m=mj.MjModel.from_xml_string(ET.tostring(xml.getroot(),encoding="unicode"))
    c,x,yaw,peak=test(m,.20)
    rows.append([mass,mu,height,.20,10,x,peak,x>2.1 and peak<10])
write("revB-bevel.csv","mass_kg mu sill_mm speed_mps run_per_rise final_x_m peak_tilt_deg cleared",rows)
print("Beveled bench strips cleared",sum(r[-1] for r in rows),"/",len(rows))
