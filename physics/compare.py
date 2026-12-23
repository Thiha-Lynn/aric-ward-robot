"""Sensitivity to support diameter and approach velocity on raised strips."""
from check import itertools, model, trial, write
rows=[]
for r,mass,h in itertools.product([.035,.05,.0625],[0,2,5],[2,5,10,15,20]):
    m=model(mass,.45,h,support_radius=r)
    for v in [.15,.20,.35]:
        rows.append([r*2000,mass,h,v,*trial(m,v,0,True)])
write("support-options.csv","support_diameter_mm payload_kg raised_strip_mm target_mps final_x_m peak_tilt_deg cleared",rows)
for diameter,v in itertools.product([70,100,125],[.15,.20,.35]):
    print(diameter,v,[sum(row[-1] for row in rows if row[0]==diameter and row[2]==h and row[3]==v) for h in [2,5,10,15,20]])
