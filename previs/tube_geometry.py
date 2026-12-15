"""Swept tubes with parallel-transported frames, including closed curves."""
import math
import numpy as np

def make_tube(face):
 def tube(points,r,m,sides=8):
  p=np.asarray(points,dtype=float)
  if len(p)<2 or r<=0:raise ValueError('Invalid tube')
  closed=np.linalg.norm(p[0]-p[-1])<1e-7
  q=p[:-1] if closed else p
  tangent=[]
  for i in range(len(q)):
   if closed:t=q[(i+1)%len(q)]-q[(i-1)%len(q)]
   else:t=q[min(i+1,len(q)-1)]-q[max(0,i-1)]
   n=np.linalg.norm(t)
   if n<1e-9:raise ValueError('Repeated tube point')
   tangent.append(t/n)
  t=tangent[0];ref=np.eye(3)[int(np.argmin(abs(t)))]
  u=np.cross(t,ref);u/=np.linalg.norm(u)
  first=u.copy();rings=[]
  for c,t in zip(q,tangent):
   u=u-t*np.dot(u,t);n=np.linalg.norm(u)
   if n<1e-8:
    u=np.cross(t,np.eye(3)[int(np.argmin(abs(t)))]);n=np.linalg.norm(u)
   u/=n;v=np.cross(t,u)
   rings.append([c+r*(u*math.cos(k*math.tau/sides)+v*math.sin(k*math.tau/sides)) for k in range(sides)])
  if closed:rings.append(rings[0])
  for a,b in zip(rings,rings[1:]):
   for k in range(sides):
    j=(k+1)%sides;face(m,[a[k],a[j],b[j],b[k]])
  if not closed:
   face(m,rings[0][::-1]);face(m,rings[-1])
 return tube
