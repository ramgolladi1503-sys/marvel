"""Original non-likeness figure studies. Local coordinates are Y-up, facing +Z.
The caller supplies mesh emission and material indices. Static posed geometry.
"""
import math
import numpy as np

def figure(emit,pipe,origin,rotation,skin,cloth,hair,pose='standing'):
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
    # Tailored torso and fabric folds.
    loft([(.79,.17,.115,0,0),(.86,.19,.12,0,0),(.99,.16,.10,0,0),
          (1.12,.19,.115,0,0),(1.27,.235,.13,0,0),(1.34,.22,.12,0,0),
          (1.39,.12,.09,0,0)],cloth,32,.025)
    loft([(1.35,.082,.075,0,0),(1.49,.075,.065,0,0)],skin)
    # Seams and breast pockets.
    line([(0,.84,.12),(0,1.07,.12),(0,1.34,.12)],.008,cloth)
    for x in [-.115,.115]:
        face(cloth,[(x-.06,1.19,.119),(x+.06,1.19,.119),(x+.06,1.29,.125),(x-.06,1.29,.125)])
        line([(x-.055,1.265,.13),(x+.055,1.265,.13)],.005,hair)
    # Head, jaw, ears, nose and hairline.
    loft([(1.46,.055,.065,0,.016),(1.49,.09,.086,0,.01),
          (1.54,.10,.091,0,0),(1.60,.107,.10,0,0),
          (1.66,.105,.096,0,-.005),(1.72,.088,.084,0,-.01),(1.75,.04,.045,0,-.012)],skin,32)
    ell((0,1.59,.102),(.032,.063,.037),skin)
    for x in [-.107,.107]:ell((x,1.59,-.005),(.021,.043,.026),skin)
    for x in [-.046,.046]:
        ell((x,1.617,.092),(.023,.009,.010),15)
        ell((x,1.617,.101),(.007,.008,.006),hair,12,8)
        line([(x-.023,1.619,.096),(x,1.626,.101),(x+.023,1.619,.096)],.004,skin)
        line([(x-.021,1.614,.097),(x,1.608,.100),(x+.021,1.614,.097)],.003,skin)
        line([(x-.031,1.643,.086),(x,1.65,.096),(x+.03,1.644,.086)],.009,hair)
    line([(-.033,1.53,.096),(0,1.526,.10),(.032,1.53,.096)],.004,16)
    for x in [-.018,.018]:ell((x,1.57,.124),(.009,.004,.006),hair,10,6)
    ell((0,1.696,-.024),(.109,.068,.107),hair,24,12)
    for k in range(13):
        t=math.pi*k/12
        line([(.105*math.cos(t),1.64+.04*math.sin(t),-.02-.09*math.sin(t)),
              (.08*math.cos(t),1.74,-.02-.06*math.sin(t)),(0,1.758,-.02)],.006,hair,5)
    # Trouser legs and boots.
    for x in [-.092,.092]:
        if pose=='seated':
            limb([(x,.85,0),(x*1.05,.82,.22),(x*1.07,.78,.43),(x*1.09,.56,.44),(x*1.12,.40,.43)],[.108,.099,.076,.073,.056],cloth)
            ell((x*1.12,.38,.49),(.078,.083,.17),hair)
        else:
            limb([(x,.85,0),(x*1.08,.64,.012),(x*1.05,.45,.018),(x*1.09,.24,0),(x*1.12,.10,0)],[.108,.099,.076,.073,.056],cloth)
            ell((x*1.12,.08,.064),(.078,.083,.17),hair)
            line([(x*1.12-.06,.12,.08),(x*1.12,.14,.15),(x*1.12+.06,.12,.08)],.008,cloth)
    # Arms either hang at the sides or reach forward toward the examination.
    for side in [-1,1]:
        shoulder=[side*.21,1.31,0]
        if pose=='seated':
            elbow=[side*.27,1.04,.13];wrist=[side*.13,.91,.31]
        elif pose=='reaching':
            elbow=[side*.24,1.12,.28];wrist=[side*.14,1.02,.53]
        else:
            elbow=[side*.29,1.08,.015];wrist=[side*.29,.89,.07]
        mid=(np.array(shoulder)+np.array(elbow))/2
        limb([shoulder,mid,elbow],[.085,.073,.061],cloth)
        mid=(np.array(elbow)+np.array(wrist))/2
        limb([elbow,mid,wrist],[.059,.052,.036],skin)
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
