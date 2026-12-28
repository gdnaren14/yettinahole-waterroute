"""Uniform-flow screening only. Unit inputs: metres, seconds, m3/s."""
import math

def trapezoid(b,y,z):
    if b<=0 or y<0 or z<0: raise ValueError("invalid geometry")
    return (b+z*y)*y, b+2*y*math.sqrt(1+z*z), b+2*z*y

def manning_q(b,y,z,n,s):
    if n<=0 or s<=0: raise ValueError("roughness and slope must be positive")
    a,p,_=trapezoid(b,y,z)
    return a*(a/p)**(2/3)*math.sqrt(s)/n

def normal_depth(q,b,z,n,s,max_depth=8):
    if q<0: raise ValueError("negative flow")
    if q==0:return 0.
    if manning_q(b,max_depth,z,n,s)<q:raise ValueError("insufficient depth range")
    lo,hi=0.,max_depth
    for _ in range(70):
        mid=(lo+hi)/2
        if manning_q(b,mid,z,n,s)<q:lo=mid
        else:hi=mid
    return (lo+hi)/2

def flow_properties(q,b,z,n,s):
    y=normal_depth(q,b,z,n,s); a,p,t=trapezoid(b,y,z)
    v=q/a if a else 0.
    return dict(depth_m=y,area_m2=a,wetted_perimeter_m=p,top_width_m=t,velocity_m_s=v,froude=v/math.sqrt(9.81*a/t) if a else 0.)
