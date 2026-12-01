"""DHARMia D02: exploratory models, not hardware settings or experimental results.
Run: python 03_variable_curvature_and_maps.py
Requires numpy, matplotlib. Angles radians internally, lengths mm.
Paper: Sonaike et al. (2020), doi:10.1109/IROS45743.2020.9341692, Eq. 2-4.
"""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent
FIGURES = OUT / "figures"
DATA = OUT / "data"
FIGURES.mkdir(exist_ok=True)
DATA.mkdir(exist_ok=True)
P0 = 6.741       # paper extended pitch, mm/turn
R = 2.325        # paper modelling radius, mm (not DHARMia specification)
L0 = 10.0        # illustrative initial length per module, mm
RATE = 0.3573    # magnitude of paper nominal time-fit slope at 1 A
LAG = 17.1       # paper nominal thermal lag, s
QMAX = 2.0       # assumed illustrative pitch reduction cap, mm/turn
ANGLES = np.deg2rad([0,120,240])
U = np.column_stack((np.cos(ANGLES),np.sin(ANGLES))) # effective shortened sides, y/z


def actuation_map(current, time):
    """Hypothesis: current-squared dose scaling of paper's fixed-current slope.
    q is positive pitch reduction. Saturation is assumed, not fitted. No cooling/reset.
    I=0 or t=0 gives zero. NOT a prescription for energising an SMA.
    """
    current, time = np.asarray(current,dtype=float), np.asarray(time,dtype=float)
    if np.any(current < 0) or np.any(time < 0):
        raise ValueError('Nonnegative current and time required')
    return np.clip(RATE*np.maximum(0,(current/1.0)**2*time-LAG),0,QMAX)


def pitch_to_local(q):
    """Paper-inspired three imaginary lines; scaled to 10 mm teaching modules.
    q: reductions on three effective sides opposite heated sectors, mm/turn.
    Mean length and signed bending vector in material y/z directions.
    """
    q = np.asarray(q,dtype=float)
    if q.shape != (3,) or np.any(q < 0) or np.any(q >= P0):
        raise ValueError('Three valid pitch reductions needed')
    lines = L0*(1-q/P0)
    length = lines.mean()
    k = -2*(lines @ U)/(3*R*length) # units mm^-1
    return length, k


def rotation(w):
    """Rodrigues rotation from a local rotation vector."""
    a = np.linalg.norm(w)
    if a < 1e-14: return np.eye(3)
    x,y,z = w/a
    K = np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*(K@K)


def backbone(modules, smooth=False, steps=300):
    """Integrate position and orientation along the actual shortened backbone.
    Piecewise constant curvature or smooth assumed within-module variation.
    k(s)=k_mean*(1-cos(2*pi*u)) has mean k_mean, zero at boundaries.
    The local bending plane is fixed within each module; no twist or load.
    """
    p=np.zeros(3); A=np.eye(3); points=[p.copy()]; ss=[0.]; curv=[]; ends=[]
    for length,k in modules:
        ds=length/steps
        for j in range(steps):
            u=(j+0.5)/steps
            factor=1-np.cos(2*np.pi*u) if smooth else 1.
            ky,kz=k*factor
            w=np.array([0.,-kz,ky])*ds
            # midpoint tangent approximates the translation; rotation is exact per step
            p=p+A@rotation(w/2)@np.array([ds,0.,0.])
            A=A@rotation(w)
            points.append(p.copy()); ss.append(ss[-1]+ds); curv.append([ss[-1]-ds/2,ky,kz])
        ends.append(len(points)-1)
    return np.asarray(points), A, np.asarray(curv), ends


def pose(points,A):
    tangent=A[:,0]
    return (*points[-1],np.degrees(np.arctan2(tangent[1],tangent[0])),
            np.degrees(np.arctan2(tangent[2],np.hypot(tangent[0],tangent[1]))))


def q_for_angle(theta_deg):
    """Ideal inverse for one effective shortened side (positive angle magnitude)."""
    q=3*R*P0*np.deg2rad(theta_deg)/(2*L0)
    if q < 0 or q > QMAX: raise ValueError('Outside illustrative single-side range')
    return q


def tests():
    p,A,_,_=backbone([(30.,np.array([0.,0.]))]); assert np.allclose(p[-1],[30,0,0])
    k=np.pi/4/30
    p,A,_,_=backbone([(30.,np.array([k,0.]))],steps=1000)
    assert np.allclose(p[-1],[np.sin(np.pi/4)/k,(1-np.cos(np.pi/4))/k,0],atol=1e-5)
    l,kvec=pitch_to_local([1,1,1]); assert np.linalg.norm(kvec)<1e-12 and l<L0
    l,kvec=pitch_to_local([q_for_angle(20),0,0]); assert np.isclose(np.linalg.norm(kvec)*l,np.deg2rad(20))
    assert actuation_map(0,100)==0 and actuation_map(1,0)==0
    p,A,_,_=backbone([(l,kvec)],True); assert np.isclose(np.arctan2(A[1,0],A[0,0]),np.deg2rad(20))
    assert np.allclose(A.T@A,np.eye(3),atol=1e-10)
    print('Mathematical self-checks PASS (not physical validation)')


def main():
    tests()
    # Same 30 mm arc length and 45 degree final angle, different bending distributions.
    cases={'Uniform 15/15/15°':[15,15,15],'Early bend 35/10/0°':[35,10,0], 'Late bend 0/10/35°':[0,10,35]}
    fig,axs=plt.subplots(1,2,figsize=(11,4.2),layout='constrained')
    rows=[]
    for name,angles in cases.items():
        mods=[(10.,np.array([np.deg2rad(a)/10,0.])) for a in angles]
        pts,A,c,ends=backbone(mods,False)
        axs[0].plot(pts[:,0],pts[:,1],lw=2,label=name); axs[0].scatter(pts[ends,0],pts[ends,1],s=17)
        axs[1].plot(c[:,0],c[:,1],lw=2,label=name)
        rows.append([name,*pose(pts,A)])
    axs[0].set(xlabel='Forward x (mm)',ylabel='Sideways y (mm)',title='Same final direction, different tip positions'); axs[0].axis('equal')
    axs[1].set(xlabel='Arc length s (mm)',ylabel='Signed curvature (1/mm)',title='Curvature varies along the backbone')
    for ax in axs: ax.grid(alpha=.2); ax.legend(fontsize=8)
    fig.savefig(FIGURES/'D02_local_angles.png',dpi=180); plt.close(fig)
    # Compare PCC and smooth profile using same local angle totals.
    mods=[(10.,np.array([np.deg2rad(a)/10,0.])) for a in [35,10,0]]
    fig,axs=plt.subplots(1,2,figsize=(11,4.2),layout='constrained')
    for smooth,label in [(False,'Piecewise constant'),(True,'Smooth assumed profile')]:
        pts,A,c,_=backbone(mods,smooth); axs[0].plot(pts[:,0],pts[:,1],lw=2,label=label); axs[1].plot(c[:,0],c[:,1],lw=2,label=label)
        rows.append([label,*pose(pts,A)])
    axs[0].set(xlabel='Forward x (mm)',ylabel='Sideways y (mm)',title='Piecewise vs smooth variable curvature'); axs[0].axis('equal')
    axs[1].set(xlabel='Arc length s (mm)',ylabel='Curvature (1/mm)',title='Different local curvature profiles')
    for ax in axs: ax.grid(alpha=.2); ax.legend(fontsize=8)
    fig.savefig(FIGURES/'D02_smooth_curvature.png',dpi=180); plt.close(fig)
    t=np.linspace(0,40,401); fig,ax=plt.subplots(figsize=(7.5,4.5),layout='constrained')
    for I in [.75,1.,1.25]: ax.plot(t,actuation_map(I,t),lw=2,label=f'{I:g} A (simulation only)')
    ax.set(xlabel='Activation time (s)',ylabel='Pitch reduction q (mm/turn)',title='Hypothetical current-time map; not measured data'); ax.grid(alpha=.2); ax.legend()
    fig.savefig(FIGURES/'D02_actuation_map.png',dpi=180); plt.close(fig)
    # Integrated example: fresh/reset model, each entry is a separate activation site.
    curr=np.array([[1,0,0],[0,1,0],[0,0,0]],float); times=np.array([[20,0,0],[0,19,0],[0,0,0]],float)
    q=actuation_map(curr,times); mods=[pitch_to_local(a) for a in q]
    pts,A,c,ends=backbone(mods,True); rows.append(['Integrated 3D example',*pose(pts,A)])
    fig=plt.figure(figsize=(7.5,5.1),layout='constrained'); ax=fig.add_subplot(111,projection='3d')
    ax.plot(*pts.T,lw=3); ax.scatter(*pts[ends].T,s=35); ax.quiver(*pts[-1],*A[:,0],length=5,color='tab:orange')
    ax.set(xlabel='x (mm)',ylabel='y (mm)',zlabel='z (mm)',title='Pitch inputs → 3D backbone and tip direction')
    ax.set_box_aspect((30,12,12)); fig.savefig(FIGURES/'D02_integrated_pose.png',dpi=180); plt.close(fig)
    with (DATA/'D02_pose_results.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['case','x_mm','y_mm','z_mm','tip_yaw_deg','tip_elevation_deg']); w.writerows(rows)
    np.savetxt(DATA/'D02_tip_rotation_matrix.csv',A,delimiter=',',fmt='%.8f')
    for row in rows: print(row[0],np.round(row[1:],3))
    print('Example q by module:',q); print('Local bend magnitudes:',[round(np.degrees(np.linalg.norm(k)*l),3) for l,k in mods]); print('20 degree target pitch reduction:',q_for_angle(20))

if __name__=='__main__': main()
