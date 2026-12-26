# Двор: одна сцена, две камеры. Blender -b -P hof.py -- OUT sonne|regen W H SAMPLES
import bpy,sys,math,time,numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; OUT,ST,W,H,SA=a[0],a[1],int(a[2]),int(a[3]),int(a[4]); RAIN=ST in('regen','film','schleife'); TAG=ST.startswith('tag'); INN=RAIN or TAG; FR=a[5] if len(a)>5 else '0-0'; t0=time.time()
rng=np.random.default_rng(3); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def nd(m,t,**k):
    n=m.node_tree.nodes.new(t)
    for q,v in k.items(): setattr(n,q,v)
    return n
def new(n): m=bpy.data.materials.new(n); m.use_nodes=True; m.node_tree.nodes.clear(); return m
FOG=(.36,.42,.49,1) if RAIN else (.86,.80,.66,1); FD=(9,95) if RAIN else (35,260)
if ST=='tag18': FOG=(.95,.62,.34,1)
if ST=='tag21': FOG=(.10,.15,.26,1)
if ST=='tag01': FOG=(.010,.016,.032,1)
def out(m,sh):   # дымка по расстоянию
    L=m.node_tree.links; o=nd(m,'ShaderNodeOutputMaterial'); c=nd(m,'ShaderNodeCameraData'); r=nd(m,'ShaderNodeMapRange'); r.inputs[1].default_value,r.inputs[2].default_value=FD; r.inputs[4].default_value=.80 if RAIN else .42
    e=nd(m,'ShaderNodeEmission'); e.inputs[0].default_value=FOG; e.inputs[1].default_value=.62 if RAIN else 1.0; x=nd(m,'ShaderNodeMixShader'); L.new(c.outputs['View Distance'],r.inputs[0]); L.new(r.outputs[0],x.inputs[0]); L.new(sh,x.inputs[1]); L.new(e.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0])
def wood(n,c1,c2,rough=.75,sc_=(1.2,14,14),wet=0):
    m=new(n); L=m.node_tree.links; tc=nd(m,'ShaderNodeTexCoord'); oi=nd(m,'ShaderNodeObjectInfo'); mp=nd(m,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc_
    ad=nd(m,'ShaderNodeVectorMath',operation='SCALE'); ad.inputs[0].default_value=(37,19,53); L.new(oi.outputs['Random'],ad.inputs['Scale']); L.new(ad.outputs[0],mp.inputs['Location']); L.new(tc.outputs['Object'],mp.inputs['Vector'])
    no=nd(m,'ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=9; no.inputs['Roughness'].default_value=.68; no.inputs['Distortion'].default_value=.7; L.new(mp.outputs[0],no.inputs['Vector'])
    r=nd(m,'ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.70; r.color_ramp.elements[0].color=(*c1,1); r.color_ramp.elements[1].color=(*c2,1); L.new(no.outputs[0],r.inputs[0])
    hs=nd(m,'ShaderNodeHueSaturation'); mr=nd(m,'ShaderNodeMapRange'); mr.inputs[3].default_value=.55; mr.inputs[4].default_value=1.35; L.new(oi.outputs['Random'],mr.inputs[0]); L.new(mr.outputs[0],hs.inputs['Value']); L.new(r.outputs[0],hs.inputs['Color'])
    b=nd(m,'ShaderNodeBsdfPrincipled'); L.new(hs.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; bu=nd(m,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.45; bu.inputs['Distance'].default_value=.01; L.new(no.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal']); out(m,b.outputs[0]); return m
def plain(n,c,r=.7,e=0,m_=0):
    m=new(n); b=nd(m,'ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m_
    if e: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e
    out(m,b.outputs[0]); return m
def curves(name,P,rad,cols,trans=.35,rough=.6):   # P: n,k,3
    n,k,_=P.shape; c=bpy.data.hair_curves.new(name); c.add_curves([k]*n); c.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel())
    q=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); q.data.foreach_set('value',rad.astype(np.float32).ravel())
    w=c.attributes.new('col','FLOAT_COLOR','CURVE'); w.data.foreach_set('color',np.concatenate([cols,np.ones((n,1))],1).astype(np.float32).ravel())
    m=new(name); L=m.node_tree.links; at=nd(m,'ShaderNodeAttribute',attribute_name='col'); d=nd(m,'ShaderNodeBsdfDiffuse'); t=nd(m,'ShaderNodeBsdfTranslucent'); g=nd(m,'ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.38; x=nd(m,'ShaderNodeMixShader'); x.inputs[0].default_value=trans; y=nd(m,'ShaderNodeMixShader'); y.inputs[0].default_value=.10 if RAIN else .05
    L.new(at.outputs['Color'],d.inputs[0]); L.new(at.outputs['Color'],t.inputs[0]); L.new(d.outputs[0],x.inputs[1]); L.new(t.outputs[0],x.inputs[2]); L.new(x.outputs[0],y.inputs[1]); L.new(g.outputs[0],y.inputs[2]); out(m,y.outputs[0]); c.materials.append(m)
    o=bpy.data.objects.new(name,c); sc.collection.objects.link(o); return o
def cube(x,y,z,w,d,h,m,rz=0,ry=0,rx=0,bev=.006):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z)); o=bpy.context.object; o.scale=(w,d,h); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.rotation_euler=(rx,ry,rz); o.data.materials.append(m)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    return o
old=wood('old',(.060,.040,.028),(.235,.165,.110),.75,(14,14,1.1)); dach=wood('dach',(.055,.036,.025),(.20,.14,.09)); post=wood('post',(.045,.028,.018),(.19,.12,.07),.7,(9,9,1)); beam=wood('beam',(.045,.028,.018),(.19,.12,.07),.7,(1.0,9,9)); floor=wood('floor',(.075,.052,.036),(.25,.18,.12),.42 if RAIN else .6,(10,.9,10)); ch=wood('chair',(.23,.15,.085),(.52,.37,.235),.5,(8,8,1.4))
# --- луг
def hgt(x,y): return .10*np.sin(x*.21+1)+.16*np.sin(y*.11+.5)+.05*np.sin(x*.7+y*.4)-.14
g=60; xs=np.linspace(-70,70,g); ys=np.linspace(-1,140,g) if not TAG else np.linspace(-90,50,g); V=[(x,y,float(hgt(x,y))*min(1,max(0,y/4))) for y in ys for x in xs]; F=[(i*g+j,i*g+j+1,(i+1)*g+j+1,(i+1)*g+j) for i in range(g-1) for j in range(g-1)]
me=bpy.data.meshes.new('gr'); me.from_pydata(V,[],F); gr=bpy.data.objects.new('gr',me); sc.collection.objects.link(gr); me.materials.append(plain('erde',(.060,.062,.026),.95))
N=330000; u=rng.random(N); y=.5+ (62*u**2.1); x=rng.uniform(-1,1,N)*(3.5+y*.85); path=np.exp(-(x/ (.55+.12*np.sin(y*.5)))**2)*(y<17.2)
pat=.5+.5*np.sin(x*.9+2*np.sin(y*.35))*np.sin(y*.6+1.3*np.sin(x*.5)); hh=rng.gamma(6,1/6,N)*(.115+.16*pat+.004*y)*(1-.60*path); keep=rng.random(N)>path*.12; x,y,hh,pat=x[keep],y[keep],hh[keep],pat[keep]; n=len(x)
z=hgt(x,y)*np.clip(y/4,0,1); an=rng.uniform(0,6.28,n); be=rng.uniform(.15,.75,n)*hh; wd=.25*hh; k=5; s=np.linspace(0,1,k)[None]
P=np.stack([x[:,None]+(np.cos(an)*be)[:,None]*s**2+wd[:,None]*s**2,y[:,None]+(np.sin(an)*be)[:,None]*s**2,z[:,None]+hh[:,None]*(s-.18*s**2)],2)
dry=np.clip(rng.normal(.22,.2,n)+.25*(1-pat),0,1)[:,None]; c=(1-dry)*np.array([[.085,.165,.028]])+dry*np.array([[.36,.30,.115]]); c*=rng.uniform(.6,1.3,(n,1)); c*=1.0 if RAIN else 1
rad=(.0024+.00022*y)[:,None]*(1-.85*s**2); curves('gras',P,rad*np.ones((n,k)),c,.45)
if TAG:   # links, rechts und hinter der Scheune: sonst liegt dort nackte Erde
    r2=np.random.default_rng(77); N=420000; y=14-50*r2.random(N)**1.15; x=r2.uniform(-42,42,N); ok=((np.abs(x)>6.6)|(y<-27))&((y<0)|(np.abs(x)>3.0+np.maximum(y,0)*.80)); x,y=x[ok],y[ok]; n=len(x)
    pat=.5+.5*np.sin(x*.9+2*np.sin(y*.35))*np.sin(y*.6+1.3*np.sin(x*.5)); hh=r2.gamma(6,1/6,n)*(.13+.17*pat+.004*np.abs(y)); z=hgt(x,y)*np.clip(y/4,0,1); an=r2.uniform(0,6.28,n); be=r2.uniform(.15,.75,n)*hh; wd=.25*hh
    P=np.stack([x[:,None]+(np.cos(an)*be)[:,None]*s**2+wd[:,None]*s**2,y[:,None]+(np.sin(an)*be)[:,None]*s**2,z[:,None]+hh[:,None]*(s-.18*s**2)],2)
    dry=np.clip(r2.normal(.22,.2,n)+.25*(1-pat),0,1)[:,None]; c=((1-dry)*np.array([[.085,.165,.028]])+dry*np.array([[.36,.30,.115]]))*r2.uniform(.6,1.3,(n,1)); curves('gras2',P,(.0062*(1-.85*s**2))*np.ones((n,k)),c,.45)
# цветы и колоски
n=5200; y=1+36*rng.random(n)**1.7; x=rng.uniform(-1,1,n)*(3.5+y*.8); ok=(np.abs(x)>1.0)|(y>18); x,y=x[ok],y[ok]; n=len(x); z0=hgt(x,y)*np.clip(y/4,0,1); h=rng.uniform(.26,.52,n); s=np.linspace(0,1,3)[None]
P=np.stack([x[:,None]+.05*s**2,y[:,None]+0*s,z0[:,None]+h[:,None]*s],2); curves('stiel',P,np.full((n,3),.0018),np.tile([[.09,.15,.04]],(n,1)))
top=np.stack([x+.05,y,z0+h],1); s2=np.linspace(-1,1,3)[None]; P=top[:,None,:]+np.stack([0*s2,0*s2,s2*.010],2); pal=np.array([[.85,.84,.76],[.85,.62,.10],[.42,.28,.62],[.80,.80,.74]]); curves('bluete',np.broadcast_to(P,(n,3,3)).copy(),np.tile([[.010,.019,.012]],(n,1))*rng.uniform(.7,1.3,(n,1)),pal[rng.integers(0,4,n)]*(.75 if RAIN else 1),.3)
# --- деревья: листва из коротких мазков
LP=[];LC=[];tr=plain('stamm',(.055,.040,.030),.9)
for i in range(96):
    bu=i>=40; ty=rng.uniform(66,96) if not bu else rng.uniform(63,70); tx=-80+160*((i%56 if bu else i)+.5)/(56 if bu else 40)+rng.uniform(-2.5,2.5); R=rng.uniform(4.0,7.8) if not bu else rng.uniform(2.4,4.6); th=R*(rng.uniform(1.0,1.45) if not bu else rng.uniform(.5,.85)); base=rng.uniform(1.0,2.4) if not bu else -.6
    ty=ty if not TAG else -(ty-38); m=42 if not bu else 26; cc=rng.normal(size=(m,3)); cc/=np.linalg.norm(cc,axis=1)[:,None]; cc*=rng.uniform(.25,.86,(m,1)); q=17000 if not bu else 9000; ci=rng.integers(0,m,q); d=rng.normal(size=(q,3)); d/=np.linalg.norm(d,axis=1)[:,None]; r=rng.uniform(.55,1.0,(q,1))*(rng.uniform(.17,.34,(m,1)) if not bu else rng.uniform(.35,.70,(m,1)))[ci]
    p=(cc[ci]+d*r)*np.array([R,R,th])+np.array([tx,ty,base+th*.95]); p=p[p[:,2]>-.2]; f=rng.normal(size=p.shape)*.075; LP.append(np.stack([p-f,p,p+f],1)); b=np.array([.072,.115,.022])*rng.uniform(.6,1.5)*np.array([rng.uniform(.85,1.5),1,1]); LC.append(b*rng.uniform(.6,1.4,(len(p),1)))
    if bu: continue
    bpy.ops.mesh.primitive_cylinder_add(radius=.17,depth=5,location=(tx,ty,2.0)); bpy.context.object.data.materials.append(tr)
LP=np.concatenate(LP); curves('laub',LP,np.tile([[.03,.062,.03]],(len(LP),1)),np.concatenate(LC)*(.6 if RAIN else 1),.4)
# --- стул
def join(os,n):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os: 
        bpy.context.view_layer.objects.active=o; o.select_set(True)
    bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); o=bpy.context.object; o.name=n; bpy.ops.object.transform_apply(); o.location=(0,0,0); bpy.context.scene.cursor.location=(0,0,0); bpy.ops.object.origin_set(type='ORIGIN_CURSOR'); return o
def chair():
    q=[cube(0,0,.45,.42,.41,.028,ch)]
    for x in(-.185,.185): q+=[cube(x,.18,.225,.03,.03,.45,ch),cube(x,-.185,.44,.03,.03,.90,ch,rx=.06)]
    for z in(.62,.735,.85): q.append(cube(0,-.20-(z-.45)*.06,z,.37,.016,.062,ch,rx=.06))
    q+=[cube(0,.18,.20,.36,.018,.022,ch),cube(-.185,0,.20,.018,.36,.022,ch),cube(.185,0,.20,.018,.36,.022,ch)]; return join(q,'stuhl')
st=chair(); st.location=(0,-60,0)
def rows(ys,gz,xs):
    for yy in ys:
        for x in xs:
            for sg in(-1,1):
                o=bpy.data.objects.new('s',st.data); X=sg*x+rng.normal(0,.012); Y=yy+rng.normal(0,.015); o.location=(X,Y,gz(X,Y)); o.rotation_euler=(0,0,rng.normal(0,.03)); sc.collection.objects.link(o)
# --- арка с зеленью
def arch(y,z0,w=2.3,h=2.75):
    for x in(-w/2,w/2): cube(x,y,z0+h/2,.10,.10,h,post)
    cube(0,y,z0+h,w+.5,.11,.12,beam); n=5200; t=rng.random(n)**.75; px=-w/2-.28+t*(w*.86); pz=z0+h+.02-.62*np.clip(1-(t/.20),0,1)**1.2*rng.random(n); c0=np.stack([px,np.full(n,y),pz],1)+rng.normal(size=(n,3))*np.array([.05,.11,.10])*(1.25-t)[:,None]; d=rng.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; d[:,2]-=.25; s=np.linspace(0,1,4)[None,:,None]; P=c0[:,None]+d[:,None]*s*.17*rng.uniform(.5,1.3,(n,1,1)); P[:,:,2]-=.05*np.linspace(0,1,4)[None]**2
    pc=np.array([[.10,.15,.06],[.17,.20,.10],[.70,.62,.42],[.80,.76,.66],[.50,.22,.12]]); curves('gruen%d'%y,P,np.tile([[.003,.009,.007,.001]],(n,1)),pc[rng.choice(5,n,p=[.36,.27,.16,.13,.08])]*rng.uniform(.6,1.3,(n,1)),.35)
gz=lambda x,y: float(hgt(x,y))*min(1,y/4)
if not RAIN and ST in('sonne','tag14'): rows([7.2+1.05*i for i in range(6)],gz,[.95,1.47,1.99,2.51]); (arch(16.6,gz(0,16.6)) if ST!='tag14' else None)
# --- сарай: ворота y=0, внутрь в минус y
BW,BD,BH=10.5,15,4.3; GW,GH=4.9,3.75
for i in range(int(BW/.205)+1):
    x=-BW/2+.205*i; top=BH+(BW/2-abs(x))*.62; w=.195+rng.normal(0,.003)
    if abs(x)<GW/2: 
        if top>GH: cube(x,0,(GH+top)/2,w,.03,top-GH,old,bev=.003)
    else: cube(x,rng.normal(0,.004),top/2,w,.03,top,old,bev=.003)
for sg in(-1,1):
    for i in range(int(BD/.215)): cube(sg*BW/2,-.1-.215*i,BH/2,.03,.206,BH,old,bev=.003)
    for i in range(5): 
        yy=-.35-3.4*i; cube(sg*(BW/2-.16),yy,BH/2,.22,.22,BH,post,bev=.012); cube(sg*(BW/2-.75),yy,BH-.62,.15,.15,1.7,beam,ry=sg*-.78,bev=.01)
    for i in range(25): cube(sg*BW/4,-.2-.62*i,BH+BW/4*.62-.05,BW/2*1.18,.09,.16,beam,ry=sg*.555,bev=.006)
    r=cube(sg*BW/4,-BD/2,BH+BW/4*.62+.10,BW/2*1.20,BD+.8,.04,dach,ry=sg*.555)
for i in range(5): cube(0,-.35-3.4*i,BH-.02,BW-.1,.24,.27,beam,bev=.012)
cube(0,-.35,GH+.13,GW+.6,.24,.26,beam,bev=.012)
for sg in(-1,1): cube(sg*(GW/2+.11),-.10,GH/2,.22,.22,GH,post,bev=.012); [cube(sg*(GW/2+.24+GW/4),.10,.28+.21*j,GW/2,.035,.20,old,bev=.003) for j in range(17)]
for i in range(int(BW/.19)+1): cube(-BW/2+.19*i,-BD/2,-.02,.183,BD,.04,floor,bev=.004)
if TAG:
    for i in range(int(BW/.205)+1): x=-BW/2+.205*i; top=BH+(BW/2-abs(x))*.62; cube(x,-BD,top/2,.195,.03,top,old,bev=.003)
if INN:
  if RAIN: rows([-3.1-1.0*i for i in range(5)],lambda x,y:0,[.85,1.36,1.87,2.38,2.89]); arch(-.95,0,2.7,2.85)
  warm=plain('gl',(1,.60,.25),.3,22); 
  for yy in(-2.0,-4.6,-7.2,-9.8):
      for i in range(15):
          t=i/14; x=-4.6+9.2*t; zz=BH-.32-.62*math.sin(math.pi*t); bpy.ops.mesh.primitive_uv_sphere_add(radius=.034,segments=16,ring_count=8,location=(x,yy,zz)); bpy.context.object.data.materials.append(warm)
      cp=np.array([[[-4.6+9.2*t,yy,BH-.27-.62*math.sin(math.pi*t)] for t in np.linspace(0,1,30)]]); curves('kabel%d'%int(yy*10),cp,np.full((1,30),.006),np.array([[.01,.01,.01]]),0)
      for x in(-2.8,0,2.8): l=bpy.data.lights.new('p','POINT'); l.energy={'tag14':8,'tag18':40,'tag21':95,'tag01':95}.get(ST,62); l.color=(1,.62,.31); l.shadow_soft_size=.25; o=bpy.data.objects.new('p',l); o.location=(x,yy,BH-.95); sc.collection.objects.link(o)
  # столы у стен
  tuch=plain('tuch',(.72,.69,.62),.9); glas=plain('kerze',(1,.66,.30),.4,9)
  for sg in(-1,1):
      cube(sg*4.25,-5.6,.74,.85,6.2,.05,tuch,bev=.01); cube(sg*3.84,-5.6,.55,.012,6.2,.38,tuch,bev=0)
      for i in range(8): bpy.ops.mesh.primitive_cylinder_add(radius=.022,depth=.13,location=(sg*4.2,-2.9-.8*i,.83)); bpy.context.object.data.materials.append(glas)
  cube(0,-BD/2,-.09,BW,BD,.02,plain('dunkel',(.004,.003,.002),1),bev=0)
  # дождь
  if RAIN:
    n=9000; y=4.4+15*rng.random(n)**1.2; x=rng.uniform(-1,1,n)*(3.2+y*.5); zz=rng.uniform(0,6.5,n); l=rng.uniform(.16,.42,n); P=np.stack([np.stack([x,y,zz],1),np.stack([x-.05*l,y,zz-l],1)],1); REG=(x.copy(),y.copy(),zz.copy(),l.copy()); m=curves('regen',P,np.full((n,2),.0011)*(1+y[:,None]*.10),np.tile([[.75,.80,.86]],(n,1)),.6)
    n=420; x=rng.uniform(-GW/2,GW/2,n); zz=rng.uniform(.1,GH,n); P=np.stack([np.stack([x,np.full(n,.22),zz],1),np.stack([x,np.full(n,.22),zz-.10],1)],1); TRA=(x.copy(),zz.copy()); tro=curves('traufe',P,np.full((n,2),.0022),np.tile([[.8,.86,.92]],(n,1)),.6)
if ST in('tag18','tag21','tag01'):
  tu=plain('tuch2',(.74,.71,.64),.9); ke=plain('kerze2',(1,.62,.26),.4,5 if ST!='tag18' else 1.5); wl=plain('gl2',(1,.60,.25),.3,26 if ST!='tag18' else 6)
  for tx in(-3.5,3.5):
    zt=gz(tx,8); cube(tx,8,zt+.75,.9,6.4,.05,tu,bev=.01)
    for sx in(-.44,.44): cube(tx+sx,8,zt+.58,.012,6.4,.32,tu,bev=0)
    for i in range(7): bpy.ops.mesh.primitive_cylinder_add(radius=.024,depth=.15,location=(tx+rng.normal(0,.05),5.3+.9*i,zt+.86)); bpy.context.object.data.materials.append(ke)
    for sx in(-.72,.72):
      for i in range(9):
        o=bpy.data.objects.new('s',st.data); Y=5.2+.7*i; o.location=(tx+sx,Y,gz(tx+sx,Y)); o.rotation_euler=(0,0,(math.pi/2 if sx>0 else -math.pi/2)+rng.normal(0,.12)); sc.collection.objects.link(o)
  for sg in(-1,1):
    cube(sg*5.6,12.2,1.7,.09,.09,3.5,post)
    pts=[]
    for i in range(23):
      t=i/22; x0,y0,z0=sg*4.6,.15,4.1; x1,y1,z1=sg*5.6,12.2,3.4; q=(x0+(x1-x0)*t,y0+(y1-y0)*t,z0+(z1-z0)*t-.75*math.sin(math.pi*t)); pts.append((q[0],q[1],q[2]+.045)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.038,segments=14,ring_count=8,location=q); bpy.context.object.data.materials.append(wl)
    curves('kab%d'%sg,np.array([pts]),np.full((1,23),.007),np.array([[.01,.01,.01]]),0)
    if ST!='tag18':
      for t in(.25,.6,.95): l=bpy.data.lights.new('p','POINT'); l.energy=46; l.color=(1,.60,.29); l.shadow_soft_size=.3; o=bpy.data.objects.new('p',l); o.location=(sg*(4.6+1.0*t)*.93,.15+12*t,3.0); sc.collection.objects.link(o)
# --- свет
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); no=nt.nodes.new('ShaderNodeTexNoise'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.1,1.1,4.2); no.inputs['Scale'].default_value=2.1; no.inputs['Detail'].default_value=8; no.inputs['Roughness'].default_value=.56
nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],rp.inputs[0]); nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],no.inputs['Vector']); cr=nt.nodes.new('ShaderNodeValToRGB'); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(no.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],mx.inputs[0]); nt.links.new(rp.outputs[0],mx.inputs[6]); nt.links.new(mx.outputs[2],bg.inputs[0])
e=rp.color_ramp.elements
if RAIN: e[0].color=(.46,.53,.61,1); e[1].color=(.13,.17,.23,1); e[1].position=.6; mx.inputs[7].default_value=(.30,.35,.42,1); cr.color_ramp.elements[0].position=.40; cr.color_ramp.elements[1].position=.72; bg.inputs[1].default_value=.62
else:
    e[0].color=(.98,.86,.66,1); e[1].color=(.10,.29,.68,1); e[1].position=.50; mx.inputs[7].default_value=(.98,.96,.92,1); cr.color_ramp.elements[0].position=.50; cr.color_ramp.elements[1].position=.74; bg.inputs[1].default_value=.72
    l=bpy.data.lights.new('sun','SUN'); l.energy=11; l.angle=.012; l.color=(1,.73,.44); o=bpy.data.objects.new('sun',l); o.rotation_euler=(math.radians(69),0,math.radians(112)); sc.collection.objects.link(o)
    if ST=='tag14': l.energy=9; l.color=(1,.90,.76); o.rotation_euler=(math.radians(40),0,math.radians(152))
    if ST=='tag18': l.energy=9; l.color=(1,.62,.32); o.rotation_euler=(math.radians(74),0,math.radians(118)); e[0].color=(1,.74,.46,1); e[1].color=(.20,.33,.60,1); mx.inputs[7].default_value=(1,.80,.62,1)
    if ST=='tag21': l.energy=.25; l.color=(.6,.75,1); e[0].color=(.42,.36,.42,1); e[1].color=(.035,.075,.20,1); mx.inputs[7].default_value=(.20,.22,.34,1); bg.inputs[1].default_value=.40
    if ST=='tag01': l.energy=.10; l.color=(.6,.75,1); e[0].color=(.022,.032,.062,1); e[1].color=(.004,.008,.022,1); mx.inputs[7].default_value=(.020,.026,.045,1); bg.inputs[1].default_value=.5
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.sensor_width=36
if RAIN: co.location=(.0,-11.4,1.72); tg=(0,0,1.98); cam.lens=27
else: co.location=(0,2.2,1.68); tg=(0,16,1.92); cam.lens=30
HO=H>W
def smooth(k): k=min(1,max(0,k)); return k*k*k*(k*(6*k-15)+10)
def kam(k):   # 0 = Wiese, 1 = Scheune
    e=smooth(k); co.location=(0,2.2+(-11.4-2.2)*e,1.68+.04*e); t=Vector((0,16+(0-16)*e,1.92+.06*e)); cam.lens=(30-3*e) if not HO else (27-2*e); cam.dof.focus_distance=11-e; co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler()
if TAG: co.location=(-1.6,19.5,1.75) if not HO else (0,19.5,1.75); tg=(0,0,2.75); cam.lens=33 if not HO else 34
co.rotation_euler=(Vector(tg)-co.location).to_track_quat('-Z','Y').to_euler(); cam.dof.use_dof=True; cam.dof.focus_distance=14 if TAG else 10 if RAIN else 11; cam.dof.aperture_fstop=2.8
sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices()
for d in pr.devices: d.use=True
sc.cycles.device='GPU'; sc.cycles.samples=SA; sc.cycles.use_denoising=True; sc.cycles.denoising_prefilter='ACCURATE'; sc.cycles.max_bounces=7; sc.cycles.sample_clamp_indirect=6
sc.render.resolution_x=W; sc.render.resolution_y=H; sc.view_settings.view_transform='AgX'
try: sc.view_settings.look='AgX - Medium High Contrast'
except TypeError: pass
sc.view_settings.exposure={'tag14':.75,'tag18':.85,'tag21':1.0,'tag01':1.0}.get(ST,.95 if RAIN else 1.05)
print('scene',round(time.time()-t0,1),flush=True)
def regen(sek):   # faellt 6.5 m in genau 1 s: Schleife ohne Naht
    x,y,zz,l=REG; z=(zz-6.5*sek)%6.5; P=np.stack([np.stack([x,y,z],1),np.stack([x-.05*l,y,z-l],1)],1); c=bpy.data.hair_curves['regen']; c.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel()); c.update_tag()
    x,zz=TRA; z=.1+(zz-.1-(GH-.1)*sek)%(GH-.1); P=np.stack([np.stack([x,np.full(len(x),.22),z],1),np.stack([x,np.full(len(x),.22),z-.10],1)],1); c=bpy.data.hair_curves['traufe']; c.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel()); c.update_tag()
if ST in('film','schleife'):
    import os
    sc.render.use_persistent_data=True; f0,f1=map(int,FR.split('-')); d=f'{OUT}/{ST}_{"hoch" if H>W else "breit"}'; os.makedirs(d,exist_ok=True); sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95
    for f in range(f0,f1+1):
        q=f'{d}/{f:04d}.jpg'
        if os.path.exists(q): continue
        kam(f/84 if ST=='film' else 1); regen((f%24)/24); sc.render.filepath=q; bpy.ops.render.render(write_still=True); print('bild',f,round(time.time()-t0,1),flush=True)
else: sc.render.filepath=f'{OUT}/{ST}{"_hoch" if H>W else ""}.png'; bpy.ops.render.render(write_still=True); print('done',ST,round(time.time()-t0,1))
