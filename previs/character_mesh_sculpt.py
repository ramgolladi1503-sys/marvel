"""Original non-likeness figure studies. Local coordinates are Y-up, facing +Z.
The caller supplies mesh emission and material indices. Static posed geometry.
"""
import math
import numpy as np

def figure(emit,pipe,origin,rotation,skin,cloth,hair,pose='standing',eyes_closed=False,hair_style='short',muscular=False):
    R=np.asarray(rotation);o=np.asarray(origin)
    def world(v):return o+R@np.asarray(v)
    def face(m,p):emit(m,[world(v) for v in p])
    def line(points,r,m,n=7):pipe([world(v) for v in points],r,m,n)
    def loft(rings,m,n=24,fold=0):
        rows=[]
        for y,rx,rz,cx,cz in rings:
            rows.append([(cx+rx*(1+fold*math.sin(k*2.4+y*25))*math.cos(k*math.tau/n),
                          y,cz+rz*(1+fold*math.sin(k*2.4+y*25))*math.sin(k*math.tau/n)) for k in range(n)])
        for a,b in zip(rows,rows[1:]):
            for k in range(n):
                q=(k+1)%n;face(m,[a[k],a[q],b[q],b[k]])
        face(m,rows[0][::-1]);face(m,rows[-1])
    def ell(c,r,m,n=16,levels=10):
        c=np.array(c);r=np.array(r);rows=[]
        for j in range(1,levels):
            phi=math.pi*j/levels
            rows.append([c+r*np.array([math.sin(phi)*math.cos(k*math.tau/n),math.cos(phi),math.sin(phi)*math.sin(k*math.tau/n)]) for k in range(n)])
        for a,b in zip(rows,rows[1:]):
            for k in range(n):q=(k+1)%n;face(m,[a[k],a[q],b[q],b[k]])
        for k in range(n):
            q=(k+1)%n;face(m,[c+[0,r[1],0],rows[0][q],rows[0][k]])
            face(m,[c-[0,r[1],0],rows[-1][k],rows[-1][q]])
    def limb(points,radii,m):
        p=np.array(points,float);rows=[]
        for i,c in enumerate(p):
            t=p[min(i+1,len(p)-1)]-p[max(i-1,0)];t/=np.linalg.norm(t)
            u=np.cross(t,[0,0,1])
            if np.linalg.norm(u)<.01:u=np.cross(t,[1,0,0])
            u/=np.linalg.norm(u);v=np.cross(t,u)
            rows.append([c+radii[i]*(u*math.cos(k*math.tau/14)+v*.9*math.sin(k*math.tau/14)) for k in range(14)])
        for a,b in zip(rows,rows[1:]):
            for k in range(14):q=(k+1)%14;face(m,[a[k],a[q],b[q],b[k]])
        face(m,rows[-1])
    if muscular:
        # Continuous sculpted torso surface with broad shoulders and soft muscle forms.
        rows=[]
        for j in range(49):
            y=.79+.60*j/48
            ys=[.79,.86,.99,1.12,1.27,1.34,1.39]
            rx=np.interp(y,ys,[.18,.21,.18,.235,.29,.27,.12])
            rz=np.interp(y,ys,[.12,.135,.12,.145,.16,.14,.09])
            row=[]
            for k in range(64):
                t=math.tau*k/64;x=rx*math.cos(t);z=rz*math.sin(t)
                front=max(0,math.sin(t))**4
                relief=0
                for side in [-1,1]:
                    relief+=.032*math.exp(-((x-side*.12)/.095)**2-((y-1.24)/.075)**2)
                    for yy in [1.04,1.12,1.19]:
                        relief+=.012*math.exp(-((x-side*.06)/.045)**2-((y-yy)/.043)**2)
                back=max(0,-math.sin(t))**4
                scap=.025*math.exp(-((abs(x)-.13)/.09)**2-((y-1.23)/.12)**2)
                row.append((x,y,z+front*relief-back*scap))
            rows.append(row)
        for a,b in zip(rows,rows[1:]):
            for k in range(64):q=(k+1)%64;face(skin,[a[k],a[q],b[q],b[k]])
    else:
        # Tailored torso and fabric folds.
        loft([(.79,.17,.115,0,0),(.86,.19,.12,0,0),(.99,.16,.10,0,0),
              (1.12,.19,.115,0,0),(1.27,.235,.13,0,0),(1.34,.22,.12,0,0),
              (1.39,.12,.09,0,0)],cloth,32,.025)
        line([(0,.84,.12),(0,1.07,.12),(0,1.34,.12)],.008,cloth)
        for x in [-.115,.115]:
            face(cloth,[(x-.06,1.19,.119),(x+.06,1.19,.119),(x+.06,1.29,.125),(x-.06,1.29,.125)])
            line([(x-.055,1.265,.13),(x+.055,1.265,.13)],.005,hair)
    loft([(1.35,.082,.075,0,0),(1.49,.075,.065,0,0)],skin)
    # Continuous facial surface with sculpted brow, sockets, cheeks, nose and jaw.
    # Features displace the same surface, so they share the head topology.
    def gauss(x,y,cx,cy,sx,sy):
        return math.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)
    def head_point(y,t):
        h=(y-1.607)/.151
        r=max(.00001,1-h*h)**.48
        jaw=1-.22*math.exp(-((y-1.485)/.038)**2)
        x=.111*r*jaw*math.sin(t)
        z=-.008+.101*r*math.cos(t)
        front=max(0,math.cos(t))**3
        d=.028*gauss(x,y,0,1.586,.025,.053)
        d+=.014*gauss(x,y,0,1.568,.032,.018)
        d+=.015*gauss(x,y,0,1.516,.057,.025)
        d+=.014*gauss(x,y,0,1.485,.054,.022)
        for side in [-1,1]:
            d+=.017*gauss(x,y,side*.063,1.566,.037,.030)
            d-=.020*gauss(x,y,side*.046,1.616,.030,.016)
            d+=.014*gauss(x,y,side*.044,1.644,.042,.017)
        return np.array([x,y,z+front*d])
    nr,nt=76,96
    rows=[[head_point(1.456+.302*j/nr,math.tau*k/nt) for k in range(nt)] for j in range(nr+1)]
    for a,b in zip(rows,rows[1:]):
        for k in range(nt):
            q=(k+1)%nt;face(skin,[a[k],a[q],b[q],b[k]])
    for side in [-1,1]:
        ell((side*.105,1.59,-.012),(.018,.038,.024),skin,24,16)
        ell((side*.117,1.59,-.003),(.005,.021,.012),16,16,10)
        x=side*.044
        def surface_z(xx,yy):
            h=(yy-1.607)/.151;r=max(.00001,1-h*h)**.48
            jaw=1-.22*math.exp(-((yy-1.485)/.038)**2)
            t=math.asin(max(-.99,min(.99,xx/(.111*r*jaw))))
            return head_point(yy,t)[2]
        if eyes_closed:
            lid=[]
            for u in np.linspace(0,1,17):
                xx=x+(u-.5)*.043;yy=1.616-.004*math.sin(math.pi*u)
                lid.append((xx,yy,surface_z(xx,yy)+.0025))
            line(lid,.0022,hair,7)
        else:
            # Almond-shaped inset eye surfaces follow the sculpted sockets.
            upper=[];lower=[]
            for u in np.linspace(0,1,17):
                xx=x+(u-.5)*.044;arc=math.sin(math.pi*u)
                yy=1.616
                upper.append((xx,yy+.008*arc,surface_z(xx,yy+.008*arc)+.002))
                lower.append((xx,yy-.006*arc,surface_z(xx,yy-.006*arc)+.002))
            for k in range(16):
                face(15,[upper[k],upper[k+1],lower[k+1],lower[k]])
            z=surface_z(x,1.616)+.004
            ell((x,1.616,z),(.006,.006,.0025),hair,16,10)
            line(upper,.0028,skin,7);line(lower,.0023,skin,7)
        pts=[]
        for u in np.linspace(0,1,13):
            xx=x+(u-.5)*.052;yy=1.646+.007*math.sin(math.pi*u)
            pts.append((xx,yy,surface_z(xx,yy)+.002))
        line(pts,.0045,hair,7)
        ell((side*.017,1.563,.128),(.008,.004,.006),16,12,8)
    for sign in [-1,1]:
        pts=[((u-.5)*.064,1.526+sign*.004*math.sin(math.pi*u),.104+.005*math.sin(math.pi*u)) for u in np.linspace(0,1,13)]
        line(pts,.004,16,7)
    # Scalp follows a variable hairline and grows over the back of the head.
    scalp=[]
    for j in range(19):
        row=[]
        for k in range(nt):
            t=math.tau*k/nt
            low=1.615+.074*math.cos(t)-.012*math.cos(2*t)
            y=low+(1.757-low)*j/18
            v=head_point(y,t);v[0]*=1.035;v[2]=-.008+(v[2]+.008)*1.045
            v[1]+=.008
            row.append(v)
        scalp.append(row)
    for a,b in zip(scalp,scalp[1:]):
        for k in range(nt):
            q=(k+1)%nt;face(hair,[a[k],a[q],b[q],b[k]])
    for k in range(28):
        t=math.tau*k/28
        pts=[]
        for j in range(9):
            u=j/8;tt=(t+.25*math.sin(math.pi*u))
            low=1.615+.074*math.cos(tt)-.012*math.cos(2*tt)
            v=head_point(low+(1.755-low)*u,tt)
            v[0]*=1.045;v[2]=-.008+(v[2]+.008)*1.055;v[1]+=.009
            pts.append(v)
        line(pts,.0018,hair,5)
    if hair_style=='shoulder_length':
        # A continuous back-of-head hair surface, ending above the shoulders.
        rows=[]
        for j in range(23):
            v=j/22;row=[]
            for k in range(49):
                t=math.pi*.50+math.pi*k/48
                rx=.11+.018*math.sin(math.pi*v)
                rz=.102+.035*math.sin(math.pi*v)
                y=1.69-v*(.34+.018*math.cos(t*9))
                ripple=.003*math.sin(t*21+v*3)
                row.append(((rx+ripple)*math.sin(t),y,-.012+(rz+ripple)*math.cos(t)-.025*v))
            rows.append(row)
        for a,b in zip(rows,rows[1:]):
            for k in range(48):face(hair,[a[k],a[k+1],b[k+1],b[k]])
        for k in range(18):
            t=math.pi*.52+math.pi*.96*k/17;pts=[]
            for v in np.linspace(0,1,12):
                rx=.112+.018*math.sin(math.pi*v);rz=.104+.035*math.sin(math.pi*v)
                pts.append((rx*math.sin(t),1.69-v*(.34+.018*math.cos(t*9)),-.012+rz*math.cos(t)-.025*v))
            line(pts,.002,hair,5)
    # Trouser legs and boots.
    for x in [-.092,.092]:
        if pose=='seated':
            limb([(x,.85,0),(x*1.05,.82,.22),(x*1.07,.78,.43),(x*1.09,.56,.44),(x*1.12,.40,.43)],[.108,.099,.076,.073,.056],cloth)
            ell((x*1.12,.38,.49),(.078,.083,.17),skin if muscular else hair)
        else:
            limb([(x,.85,0),(x*1.08,.64,.012),(x*1.05,.45,.018),(x*1.09,.24,0),(x*1.12,.10,0)],[.108,.099,.076,.073,.056],cloth)
            ell((x*1.12,.08,.064),(.078,.083,.17),skin if muscular else hair)
            if not muscular:line([(x*1.12-.06,.12,.08),(x*1.12,.14,.15),(x*1.12+.06,.12,.08)],.008,cloth)
    # Arms either hang at the sides or reach forward toward the examination.
    for side in [-1,1]:
        shoulder=[side*(.27 if muscular else .21),1.31,0]
        if pose=='seated':
            elbow=[side*.27,1.04,.13];wrist=[side*.13,.91,.31]
        elif pose=='reaching':
            elbow=[side*.24,1.22,.28];wrist=[side*.12,1.25,.53]
        else:
            elbow=[side*.29,1.08,.015];wrist=[side*.29,.89,.07]
        if muscular:
            ell((side*.265,1.30,0),(.125,.13,.13),skin,24,16)
        mid=(np.array(shoulder)+np.array(elbow))/2
        limb([shoulder,mid,elbow],[.125,.115,.085] if muscular else [.085,.073,.061],skin if muscular else cloth)
        mid=(np.array(elbow)+np.array(wrist))/2
        limb([elbow,mid,wrist],[.085,.079,.045] if muscular else [.059,.052,.036],skin)
        w=np.array(wrist)
        if pose=='reaching':
            ell(w+[0,-.025,.04],(.042,.027,.072),skin)
            for k in range(4):
                x=(k-1.5)*.017
                line([w+[x,-.03,.08],w+[x,-.04,.14-.008*abs(k-1.5)]],.008,skin,5)
        else:
            ell(w+[0,-.05,.005],(.042,.072,.027),skin)
            for k in range(4):
                x=(k-1.5)*.017
                line([w+[x,-.075,.005],w+[x,-.14+.008*abs(k-1.5),.012]],.008,skin,5)
