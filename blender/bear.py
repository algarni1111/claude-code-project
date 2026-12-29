import bpy,math,sys,time
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=int(sys.argv[2]);c.use_denoising=True;c.max_bounces=5
pc=int(sys.argv[3]);S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=pc
S.view_settings.view_transform='Khronos PBR Neutral'
try:S.view_settings.look='None'
except Exception as e:print(e)
S.view_settings.exposure=.02
def col(h):
    h=h.lstrip('#');v=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple(((x+.055)/1.055)**2.4 if x>.04 else x/12.92 for x in v)+(1,)
def mat(h,r=.8,noise=0,scale=40,coat=0,sss=0):
    m=bpy.data.materials.new(h);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=col(h);b.inputs['Roughness'].default_value=r;b.inputs['Coat Weight'].default_value=coat;b.inputs['Subsurface Weight'].default_value=sss
    if noise:
        t=n.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=8;u=n.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=noise;n.links.new(t.outputs[0],u.inputs['Height']);n.links.new(u.outputs[0],b.inputs['Normal'])
    return m
def fin(o,m,sm=True):
    o.data.materials.append(m)
    if sm:
        for p in o.data.polygons:p.use_smooth=True
    return o
def sph(m,x,y,z,a,b=None,cc=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,location=(x,y,z),rotation=rot);o=bpy.context.object;o.scale=(a,b or a,cc or a);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return fin(o,m)
def fuse(obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=bpy.context.object
    r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=.035;bpy.ops.object.modifier_apply(modifier='r')
    r=o.modifiers.new('s','SMOOTH');r.factor=.6;r.iterations=14;bpy.ops.object.modifier_apply(modifier='s')
    for p in o.data.polygons:p.use_smooth=True
    return o
def hair(o,m,count,length,rad=.0045,kids=18):
    o.data.materials.clear();o.data.materials.append(m)
    p=o.modifiers.new('h','PARTICLE_SYSTEM').particle_system.settings;p.type='HAIR';p.count=count;p.hair_length=length;p.hair_step=4;p.child_type='INTERPOLATED';p.rendered_child_count=kids;p.child_percent=1;p.clump_factor=.15;p.roughness_1=.004;p.roughness_endpoint=.008;p.roughness_2=.006;p.length_random=.4;p.root_radius=rad;p.tip_radius=rad*.25;p.radius_scale=1;p.render_step=3;p.effector_weights.gravity=0;p.factor_random=length*.02;p.object_align_factor[2]=-length*.16
fur=mat('#cf9a63',.75);lt=mat('#f0d2a4',.8);pk=mat('#e8958a',.7,0,0,0,.2);dk=mat('#1c1012',.08,coat=1);wh=mat('#fbf6ea',.85,.25,90)
# bear: pivoted groups so it can act
def piv(n,x,y,z,par=None):
    o=bpy.data.objects.new(n,None);S.collection.objects.link(o);o.location=(x,y,z);o['w']=(x,y,z);o.parent=par
    if par:o.location=(x-par['w'][0],y-par['w'][1],z-par['w'][2])
    return o
root=piv('bear',0,0,0);HD=piv('head',0,0,1.75,root);EY=piv('ey',0,0,1.75,HD);AL=piv('al',-.58,0,1.42,root);AR=piv('ar',.58,0,1.42,root)
def att(o,p):o.parent=p;o.location=Vector(o.location)-Vector(p['w']);return o
def tube(pts,r):
    q=[]
    for i in range(22):
        t=i/21*(len(pts)-1);k=min(int(t),len(pts)-2);v=Vector(pts[k]).lerp(Vector(pts[k+1]),t-k);q.append(sph(fur,*v,r*(.92+.2*i/21)))
    return q
parts=[sph(fur,0,0,.92,.88,.74,.8),sph(fur,0,0,1.5,.6,.52,.5)]
for s in(-1,1):parts+=[sph(fur,s*.4,0,.12,.37,.38,.5),sph(fur,s*.42,-.16,-.16,.34,.43,.2)]
b=att(fuse(parts),root);hair(b,fur,9000,.05)
b=att(fuse(tube([(-.5,0,1.42),(-.9,-.12,1.12),(-1.24,-.3,.74)],.22)+[sph(fur,-1.0,-.42,.92,.1,.13,.1)]),AL);hair(b,fur,2600,.05)
b=att(fuse(tube([(.5,0,1.42),(.9,-.12,1.12),(1.24,-.3,.74)],.22)+[sph(fur,1.0,-.42,.92,.1,.13,.1)]),AR);hair(b,fur,2600,.05)
parts=[sph(fur,0,-.05,2.4,1.12,.9,.88),sph(fur,-.5,-.3,2.14,.52,.48,.42),sph(fur,.5,-.3,2.14,.52,.48,.42)]
parts+=[sph(fur,-.9,.02,2.98,.3,.17,.3),sph(fur,.9,.02,2.96,.3,.17,.28),sph(fur,.98,-.2,3.06,.32,.1,.2,(.7,.45,0))]
b=att(fuse(parts),HD);hair(b,fur,9000,.045)
H=lambda o:att(o,HD)
t=H(sph(pk,-.9,-.12,2.97,.19,.08,.19));hair(t,pk,400,.02)
tum=att(sph(lt,0,-.3,.9,.58,.5,.55),root);hair(tum,lt,1800,.035)
muz=H(sph(lt,0,-.8,2.1,.54,.32,.35));hair(muz,lt,1500,.022)
br=mat('#5d3417',.9)
for s in(-1,1):
    H(sph(mat('#fffaf0',.25,coat=.6),s*.36,-.88,2.47,.2,.1,.235))
    H(sph(br,s*.36,-.865,2.49,.225,.09,.26))
    for ob in (sph(dk,s*.36,-.955,2.47,.125,.05,.16),sph(mat('#ffffff',.3),s*.36-.04,-1.0,2.535,.042,.016,.05),sph(mat('#ffffff',.3),s*.36+.045,-1.0,2.41,.02,.01,.022)):att(ob,EY)
    H(sph(br,s*.38,-.88,2.83,.13,.05,.035,(0,s*.05,0)))
    c=H(sph(pk,s*.72,-.71,2.17,.15,.05,.1,(0,0,s*.55)));hair(c,pk,250,.012)
H(sph(dk,0,-1.11,2.24,.17,.09,.105))
def smile(x,y,z,R,r,w):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=(x,y,z),rotation=(math.pi/2,0,0),major_segments=48);o=bpy.context.object
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.bisect(plane_co=(0,0,z),plane_no=(0,0,1),clear_outer=True,use_fill=True);bpy.ops.object.mode_set(mode='OBJECT');return fin(o,dk)
SM=H(smile(0,-1.115,2.07,.13,.024,0));OP=None
def half(m,x,y,z,a,b,c):
    o=sph(m,x,y,z,a,b,c);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.bisect(plane_co=(0,0,z),plane_no=(0,0,1),clear_outer=True,use_fill=True);bpy.ops.object.mode_set(mode='OBJECT');return o
OP=H(half(mat('#5e1420',.6),0,-1.06,2.08,.235,.1,.25));TG=H(sph(mat('#ee7f86',.5),0,-1.125,1.9,.12,.045,.065))
# cloth bag on a strap, woven band
cream=mat('#fff1d6',.95,.4,80);band=mat('#b3322b',.95,.4,80)
def pouch(m,x,y,z,a,b,c,w):
    bpy.ops.mesh.primitive_cube_add(location=(x,y,z));o=bpy.context.object;o.scale=(a,b,c);bpy.ops.object.transform_apply(location=False,scale=True)
    q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=5
    if w:
        tx=bpy.data.textures.new('w','CLOUDS');tx.noise_scale=.17;d=o.modifiers.new('d','DISPLACE');d.texture=tx;d.strength=w;d.mid_level=.5
    return fin(o,m)
att(pouch(cream,.72,-.64,.76,.44,.23,.4,.07),root)
fl=att(pouch(cream,.72,-.72,.93,.42,.2,.2,.05),root)
att(pouch(band,.72,-.735,.8,.43,.2,.055,0),root)
for i in range(5):
    d=att(pouch(mat('#fff1d6',.9),.72+(i-2)*.105,-.862+abs(i-2)*.012,.8,.034,.012,.034,0),root);d.rotation_euler=(0,math.pi/4,0)
st=[]
cu=bpy.data.curves.new('st','CURVE');cu.dimensions='3D';cu.bevel_depth=.045;sp=cu.splines.new('BEZIER');P3=[(-.52,-.3,1.62),(-.15,-.74,1.36),(.35,-.84,1.02),(.62,-.7,.98)];sp.bezier_points.add(3)
for q,pt in zip(sp.bezier_points,P3):q.co=pt;q.handle_left_type=q.handle_right_type='AUTO'
o=bpy.data.objects.new('st',cu);S.collection.objects.link(o);o.data.materials.append(cream);att(o,root)
root.location=(-1.7,0,.06);root.rotation_euler=(0,0,.12)
# apple
red=mat('#d0161a',.5,.04,8,.12,.05);vs=[];N=64;K=48
for i in range(K+1):
    t=i/K*math.pi;r=math.sin(t)*(1+.16*math.cos(t));z=math.cos(t)*.88-.34*math.exp(-(t/.36)**2)+.12*math.exp(-((math.pi-t)/.35)**2)
    for j in range(N):
        a=j/N*2*math.pi;w=1+.025*math.cos(5*a)*(t/math.pi);vs.append((r*w*math.cos(a),r*w*math.sin(a),z))
fs=[(i*N+j,(i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N) for i in range(K) for j in range(N)]
me=bpy.data.meshes.new('a');me.from_pydata(vs,[],fs);ap=bpy.data.objects.new('a',me);S.collection.objects.link(ap);fin(ap,red);ap.location=(1.75,-.5,.84)
bpy.ops.mesh.primitive_cylinder_add(radius=.05,depth=.55,location=(1.78,-.5,1.62),rotation=(0,.2,0));fin(bpy.context.object,mat('#5a3a22',.8))
sph(mat('#4e9a3f',.45),2.12,-.5,1.78,.32,.16,.04,(0,-.4,0))
for s in(-1,1):
    sph(dk,1.75+s*.27,-1.5,.98,.09,.05,.125);sph(mat('#ffffff',.3),1.72+s*.27,-1.55,1.02,.026,.012,.03)
bpy.ops.mesh.primitive_torus_add(major_radius=.1,minor_radius=.017,location=(1.75,-1.53,.82),rotation=(math.pi/2,0,0));o=bpy.context.object
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.bisect(plane_co=(0,0,.82),plane_no=(0,0,1),clear_outer=True,use_fill=True);bpy.ops.object.mode_set(mode='OBJECT');fin(o,dk)
# set
bpy.ops.mesh.primitive_plane_add(size=80);fin(bpy.context.object,mat('#e6c08e',.95,.5,3))
for r,h,z in((4.4,'#8a5636',.0),(4.0,'#f0dfbf',.03),(3.6,'#8a5636',.06),(3.45,'#d9a673',.09)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=r,depth=.03,location=(0,-.3,z));o=bpy.context.object;fin(o,mat(h,.95,.6,120),False);hair(o,o.data.materials[0],int(r*1500),.014,.006,14)
mud=mat('#dcb184',.95,.55,2.5);X=-13;P=[(-13,0),(13,0),(13,4)]
for i in range(18):
    x=13-i*26/18;w=26/18;P+=[(x-w*q,h) for q,h in((.12,4),(.12,4.25),(.28,4.25),(.28,4.5),(.44,4.5),(.44,4.75),(.56,4.75),(.56,4.5),(.72,4.5),(.72,4.25),(.88,4.25),(.88,4),(1,4))]
P=P[:-1]+[(-13,4)]
me=bpy.data.meshes.new('w');me.from_pydata([(x,0,z) for x,z in P],[],[list(range(len(P)))]);w=bpy.data.objects.new('w',me);S.collection.objects.link(w);w.location=(0,4.5,0);w.data.materials.append(mud);t=w.modifiers.new('t','SOLIDIFY');t.thickness=.7;b=w.modifiers.new('b','BEVEL');b.width=.07;b.segments=4
bl=mat('#8a5636',.6,.2,20)
bpy.ops.mesh.primitive_cube_add(location=(4.6,4.35,1.2));o=bpy.context.object;o.scale=(1,.5,1.2);fin(o,bl,False);bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=.997,depth=.97,location=(4.6,4.35,2.4),rotation=(math.pi/2,0,0));fin(bpy.context.object,bl,False)
for i in range(3):
    for j in range(2):
        bpy.ops.mesh.primitive_cube_add(location=(4.15+j*.9,3.84,.65+i*.85),rotation=(0,math.pi/4,0));o=bpy.context.object;o.scale=(.24,.05,.24);b=o.modifiers.new('b','BEVEL');b.width=.04;fin(o,mat('#f1b23e' if i%2 else '#f6ead2',.7),False)
tr=mat('#8a5c3a',.95,.8,14);gr=[mat('#5d8f3c',.6),mat('#76a548',.6)]
def palm(x,y,h):
    for i in range(int(h/.24)):
        bpy.ops.mesh.primitive_cone_add(vertices=20,radius1=.17,radius2=.27,depth=.32,location=(x+math.sin(i*.12)*.2,y,.1+i*.24));fin(bpy.context.object,tr)
    tx=x+math.sin(h/.24*.12)*.2;V=[];Fc=[]
    for i in range(20):
        a=i/20*6.283+.1*(i%3);el=.95 if i%2 else .25;L=2.2
        def q(t):
            r=L*t*(.9);return Vector((tx+math.cos(a)*r,y+math.sin(a)*r,h+el*1.5*t-(1.0+el*1.0)*t*t))
        for k in range(2,46):
            t=k/46;p=q(t);d=(q(t+.01)-p).normalized();sd=Vector((-math.sin(a),math.cos(a),0))
            for s in(-1,1):
                l=.62*math.sin(t*2.7+.3);tip=p+(sd*s*.8+d*.65+Vector((0,0,-.25))).normalized()*l;n=len(V);V.extend([p-d*.022,p+d*.022,tip]);Fc.append((n,n+1,n+2))
    me=bpy.data.meshes.new('f');me.from_pydata(V,[],Fc);o=bpy.data.objects.new('f',me);S.collection.objects.link(o);o.data.materials.append(gr[int(x>0)])
    dm=mat('#a8501f',.25,coat=.6)
    for i in range(40):sph(dm,tx+math.sin(i*2.4)*.34,y-.25+math.cos(i*2.4)*.2,h-.15-(i%8)*.09,.07,.07,.1)
palm(-5.4,2.6,4.2);palm(7.3,2.4,3.4)
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=col('#a9dcf0');W.node_tree.nodes['Background'].inputs[1].default_value=.75
def L(t,loc,e,size,h,tgt=(0,0,1.5)):
    d=bpy.data.lights.new('l',t);d.energy=e;d.color=col(h)[:3]
    if t=='AREA':d.size=size
    else:d.angle=size
    o=bpy.data.objects.new('l',d);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
L('SUN',(-6,-6,8),3.4,.12,'#ffe3b8');L('AREA',(2,3,5),160,3,'#ffd9a0',(-1.5,0,2.3));L('AREA',(1,-9,4),180,6,'#fff2e0')
cam=bpy.data.cameras.new('c');cam.lens=47;cam.dof.use_dof=True;cam.dof.focus_distance=11.6;cam.dof.aperture_fstop=.5;o=bpy.data.objects.new('c',cam);S.collection.objects.link(o);o.location=(0,-12.4,2.7);o.rotation_euler=(Vector((0,0,1.85))-o.location).to_track_quat('-Z','Y').to_euler();S.camera=o
cam_o=o

E=lambda x:max(0,min(1,x))
def ez(t,a,d,o=1.4):
    u=E((t-a)/d);return 1+(o+1)*(u-1)**3+o*(u-1)**2 if u<1 else 1
ap['z']=.89;kids=[o for o in S.objects if o.parent is None and o.type=='MESH' and abs(o.location.x-1.75)<.7 and abs(o.location.y+1)<.75 and o!=ap and o.location.z>.5]
AP=bpy.data.objects.new('AP',None);S.collection.objects.link(AP);AP.location=(1.75,-.5,0)
for o in kids+[ap]:o.parent=AP;o.location=Vector(o.location)-Vector((1.75,-.5,0))
def pose(t):
    look=ez(t,.75,.45);pt=ez(t,1.2,.45);yay=ez(t,2.75,.42);an=max(0,math.sin(E((t-2.35)/.45)*math.pi));u=E((t-.35)/.6);v=E((t-.95)/.35)
    AP.location=(5.2-3.45*u,-.5,math.sin(u*math.pi)*1.5+math.sin(v*math.pi)*.3);q=.16*math.exp(-((t-.95)/.06)**2)+.08*math.exp(-((t-1.3)/.06)**2);AP.scale=(1+q,1+q,1-q*1.3);AP.rotation_euler=(0,(1-u)*2,0)
    hop=abs(math.sin((t-2.75)*6.5))*.32*yay if t>2.75 else 0;br=math.sin(t*3.5)*.012
    root.location.z=.45+hop;EY.location.x=.05*ez(t,.55,.2,.5)*(1-yay)+0;AR.scale=(1+.12*pt*(1-yay),)*3;root.scale=(1-br,1-br,1+br*1.5-.13*an)
    HD.rotation_euler=(-.02+.1*look+.16*an-.1*yay,.09*math.sin(t*2.2)+.1*look,.62*look-.25*yay)
    AL.rotation_euler=(.45*an,.05+1.85*yay+.2*math.sin(t*16)*yay,0);AR.rotation_euler=(-.35*pt*(1-yay),-1.15*pt*(1-yay)-1.85*yay-.2*math.sin(t*16)*yay,.25*pt*(1-yay))
    m=max(.02,min(1.1,yay)*(.93+.09*math.sin(t*13)));OP.scale=TG.scale=(m,m,m);OP.hide_render=TG.hide_render=yay<.55;SM.hide_render=yay>=.55
    cam_o.location=(.12*t,-12.4+.12*t,2.7);cam_o.rotation_euler=(Vector((.0,0,1.95))-cam_o.location).to_track_quat('-Z','Y').to_euler()
for k in list(S.objects):
    pass
S.render.use_persistent_data=True;out=sys.argv[1]
if len(sys.argv)>4 and sys.argv[4]!='anim':ts=[(0,float(x)) for x in sys.argv[4].split(',')]
else:ts=[(i,i/12) for i in range(int(sys.argv[5]),int(sys.argv[6]),int(sys.argv[7]))]
for i,t in ts:
    a=time.time();pose(t);bpy.context.view_layer.update();S.render.filepath=out+(f'/{i:04d}.png' if sys.argv[4]=='anim' else f'_{t}.png');bpy.ops.render.render(write_still=True);print('SEC',i,round(time.time()-a,1),flush=True)
