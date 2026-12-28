#!/usr/bin/env python3
"""NW Dealer · Reels 'Mi año en marcha nórdica' a partir de Strava.
Uso:  python3 nwd_reel.py --datos pagina1.json pagina2.json ... --config config.json --video circulo|recorrido|globo|carreras|actividad [--fotogramas]
--datos: respuestas de list_activities (include_polyline=true), tal cual, y/o tracks manuales
         .gpx .tcx .fit (también .gz) o un .zip con ellos.
config.json: {"nombre":"", "foto":null, "codigo":"", "unidades":"km", "anio":2026,
  "carreras":[{"fecha":"2026-04-26","nombre":"Campeonato de Cataluña","principal":true,"etiqueta":"Copa de España"}]}
Selección (opcional): "titulo":"", "desde":"AAAA-MM-DD", "hasta":"AAAA-MM-DD", "dias":["AAAA-MM-DD"], "ids":["id de Strava"].
Tracks manuales (opcional): "zona":"Europe/Madrid", "fechas_archivo":{"ruta.gpx":"AAAA-MM-DD"} si no llevan fecha.
"""
import argparse,base64,datetime,gzip,io,json,math,os,subprocess,sys,wave,zipfile
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo
import numpy as np,cv2,cairocffi as cairo
from PIL import Image,ImageDraw,ImageFont

LOGO_B64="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"
W,H,FPS=1080,1920,30
BLUE=(10,122,234); ORANGE=(237,127,8); INK=(11,31,58); GREY=(92,110,134)
AY,AH,CX,CY=280,880,540,710
MON="ENE FEB MAR ABR MAY JUN JUL AGO SEP OCT NOV DIC".split()

def font(kind,size):
    F={'w':['/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf'],
       'k':['/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'],
       'b':['/usr/share/fonts/opentype/inter/Inter-Bold.otf'],
       's':['/usr/share/fonts/opentype/inter/Inter-SemiBold.otf']}[kind]
    for p in F+['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
        if os.path.exists(p): return ImageFont.truetype(p,size)
    return ImageFont.load_default(size)

def decode(s):
    i=lat=lng=0; out=[]
    while i<len(s):
        d=[]
        for _ in range(2):
            sh=res=0
            while True:
                b=ord(s[i])-63; i+=1; res|=(b&31)<<sh; sh+=5
                if b<32: break
            d.append(~(res>>1) if res&1 else res>>1)
        lat+=d[0]; lng+=d[1]; out.append((lat/1e5,lng/1e5))
    return np.array(out)

# ------------------------------------------------------------------ tracks manuales
def _tag(e): return e.tag.rsplit('}',1)[-1]
def _iso(x):
    if not x: return None
    d=datetime.datetime.fromisoformat(x.strip().replace('Z','+00:00'))
    return d if d.tzinfo else d.replace(tzinfo=datetime.timezone.utc)

def parse_track(name,raw):
    """Devuelve (nombre, [segmentos de (lat, lon, ele, datetime)]) de un GPX, TCX o FIT."""
    ext=name.lower().rsplit('.',1)[-1]; title=''; segs=[]
    if ext=='fit':
        try: import fitdecode
        except ImportError: sys.exit("Para leer archivos FIT instala fitdecode: pip install fitdecode")
        seg=[]; k=180/2**31
        with fitdecode.FitReader(io.BytesIO(raw)) as fr:
            for m in fr:
                if not isinstance(m,fitdecode.FitDataMessage) or m.name!='record': continue
                g=lambda f: m.get_value(f,fallback=None)
                la,lo=g('position_lat'),g('position_long')
                if la is None or lo is None: continue
                e=g('enhanced_altitude'); e=g('altitude') if e is None else e
                seg.append((la*k,lo*k,e,g('timestamp')))
        return title,[seg]
    root=ET.fromstring(raw.lstrip())
    child=lambda p,n: next((c.text for c in p.iter() if _tag(c)==n and c.text),None)
    for e in root.iter():
        t=_tag(e)
        if t in ('trk','rte') and not title: title=next((c.text for c in e if _tag(c)=='name' and c.text),'')
        if t in ('trkseg','rte','Track'):
            seg=[]
            for p in e:
                if _tag(p) in ('trkpt','rtept'):
                    la,lo,el=p.get('lat'),p.get('lon'),child(p,'ele')
                elif _tag(p)=='Trackpoint':
                    la,lo,el=child(p,'LatitudeDegrees'),child(p,'LongitudeDegrees'),child(p,'AltitudeMeters')
                else: continue
                if la is None or lo is None: continue
                tm=child(p,'time') or child(p,'Time')
                seg.append((float(la),float(lo),None if el is None else float(el),_iso(tm)))
            if seg: segs.append(seg)
    return title,segs

def track_activity(name,raw,cfg):
    title,segs=parse_track(name,raw); segs=[x for x in segs if len(x)>1]
    if not segs: print("AVISO: sin recorrido en",name); return None
    dist=moving=gain=0.0; base=None; times=[p[3] for s in segs for p in s if p[3]]
    for seg in segs:
        P=np.radians([[p[0],p[1]] for p in seg]); d=np.diff(P,axis=0)
        h=np.sin(d[:,0]/2)**2+np.cos(P[:-1,0])*np.cos(P[1:,0])*np.sin(d[:,1]/2)**2
        step=2*6371008.8*np.arcsin(np.sqrt(h)); dist+=step.sum()
        T=[p[3] for p in seg]
        if all(T):
            cum=np.r_[0,np.cumsum(step)]; j=0
            for i in range(1,len(T)):          # en movimiento: ventanas de 10 s a más de 0,5 m/s
                dt=(T[i]-T[j]).total_seconds()
                if dt>=10 or i==len(T)-1:
                    if dt>0 and (cum[i]-cum[j])/dt>0.5: moving+=dt
                    j=i
        for p in seg:                          # desnivel con umbral de 3 m contra el ruido
            if p[2] is None: continue
            if base is None or p[2]<base: base=p[2]
            elif p[2]-base>=3: gain+=p[2]-base; base=p[2]
        base=None
    stem=os.path.splitext(os.path.basename(name))[0]
    forced=(cfg.get('fechas_archivo') or {}).get(os.path.basename(name))
    if times:
        local=min(times).astimezone(ZoneInfo(cfg.get('zona') or 'Europe/Madrid'))
        start=local.strftime('%Y-%m-%dT%H:%M:%S'); elapsed=(max(times)-min(times)).total_seconds()
    else: start=None; elapsed=0
    if forced: start=forced+(start[10:] if start else 'T00:00:00')
    if not start: sys.exit(f'El archivo {os.path.basename(name)} no tiene fecha. Añade en config.json "fechas_archivo": {{"{os.path.basename(name)}":"AAAA-MM-DD"}}')
    ll=[]
    for seg in segs:
        p=np.array([[q[0],q[1]] for q in seg])
        if len(p)>600: p=p[np.linspace(0,len(p)-1,600).round().astype(int)]
        ll.append(p)
    return dict(id='manual:'+os.path.basename(name),name=title or stem,start_local=start,manual=True,ll=ll,
                summary=dict(distance=float(dist),moving_time=moving or elapsed,elapsed_time=elapsed,elevation_gain=gain))

TRACKS=('.gpx','.tcx','.fit')
def read_inputs(files,cfg):
    """Respuestas de Strava (.json), tracks sueltos (.gpx .tcx .fit, también .gz) o un .zip con ellos."""
    strava=[]; manual=[]
    def one(name,raw):
        n=name.lower()
        if n.endswith('.gz'): raw=gzip.decompress(raw); name=name[:-3]; n=n[:-3]
        if n.endswith(TRACKS):
            a=track_activity(name,raw,cfg)
            if a: manual.append(a)
        else:                                   # respuesta de Strava, tenga la extensión que tenga
            try: d=json.loads(raw); strava.extend(d['activities'] if isinstance(d,dict) else d)
            except (ValueError,KeyError): print("AVISO: formato no admitido:",name)
    for f in files:
        if f.lower().endswith('.zip'):
            with zipfile.ZipFile(f) as z:
                for n in z.namelist():
                    low=n.lower()[:-3] if n.lower().endswith('.gz') else n.lower()
                    if low.endswith(TRACKS) and '__MACOSX' not in n: one(n,z.read(n))
        else: one(f,open(f,'rb').read())
    # un track que ya viene de Strava no se cuenta dos veces
    T=lambda a: datetime.datetime.fromisoformat(a['start_local'][:19])
    for m in manual:
        if not any(abs((T(m)-T(a)).total_seconds())<300 for a in strava): strava.append(m)
    return strava

def load(files,cfg):
    seen={}
    if True:
        for a in read_inputs(files,cfg):
            day=a['start_local'][:10]; ids=[str(x) for x in cfg.get('ids') or []]; dias=cfg.get('dias') or []
            if a.get('manual') and ids: ok=True
            elif ids or dias:
                ok=str(a['id']) in ids or day in dias
            elif cfg.get('desde') or cfg.get('hasta'):
                ok=(cfg.get('desde') or '0000')<=day<=(cfg.get('hasta') or '9999')
            else: ok=day.startswith(str(cfg['anio']))
            if ok: seen[str(a['id'])]=a
    A=sorted(seen.values(),key=lambda a:a['start_local'])
    if not A: sys.exit("Ninguna actividad de los ficheros coincide con la selección.")
    faltan=[x for x in (cfg.get('ids') or []) if str(x) not in seen]
    if faltan: print("AVISO: no están en los datos las actividades",faltan)
    races={r['fecha']:r for r in cfg.get('carreras',[])}
    items=[]; byday={}
    for a in A:
        s=a['summary']; day=a['start_local'][:10]
        v=np.array([s.get('distance') or 0,s.get('moving_time') or 0,s.get('elevation_gain') or 0,1.])
        ll=a.get('ll') or []
        if a.get('reduced_polyline'):
            p=decode(a['reduced_polyline'])
            if len(p)>2 and np.ptp(p,axis=0).max()>1e-4: ll=[p]
        race=races.get(day)
        if race and day in byday:            # varias actividades el día de la carrera: van juntas
            it=byday[day]; it['v']+=v; it['ll']+=ll; it['el']+=s.get('elapsed_time') or 0; continue
        it=dict(v=v,ll=ll,name=a.get('name',''),day=day,month=int(day[5:7]),race=race,el=s.get('elapsed_time') or 0)
        if race: byday[day]=it
        items.append(it)
    return items

def surf(w,h):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h); c=cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); return s,c
def arr(s):
    s.flush(); return np.frombuffer(s.get_data(),np.uint8).reshape(s.get_height(),s.get_width(),4)
def stroke(c,segs,col,a,w):
    if a<0.01: return
    c.set_source_rgba(col[0]/255,col[1]/255,col[2]/255,min(a,1)); c.set_line_width(w)
    for q in segs:
        if len(q)<2: continue
        l=q.tolist(); c.move_to(*l[0])
        for p in l[1:]: c.line_to(*p)
    c.stroke()
def dot(c,p,r,col,a):
    c.set_source_rgba(col[0]/255,col[1]/255,col[2]/255,a); c.arc(p[0],p[1],r,0,7); c.fill()
def ss(a,b,x):
    u=min(max((x-a)/(b-a),0),1); return u*u*(3-2*u)
def cut(segs,f):
    if f>=1: return segs,(segs[-1][-1] if segs else None)
    n=f*(sum(len(s) for s in segs)-1); out=[]; tip=None
    for s in segs:
        if n<=0: break
        i=int(min(n,len(s)-1)); q=s[:i+1]
        if i<len(s)-1: q=np.vstack([q,s[i]+(s[i+1]-s[i])*(n-i)])
        out.append(q); tip=q[-1]; n-=len(s)
    return out,tip
def normalise(it,radius):
    """Centra la ruta (o rutas) y la escala a un radio común."""
    if not it['ll']: return []
    P=np.vstack(it['ll']); la,lo=P.mean(0); k=math.cos(math.radians(la))
    segs=[np.c_[(p[:,1]-lo)*k,-(p[:,0]-la)]*1e4 for p in it['ll']]
    (x,y),r=cv2.minEnclosingCircle(np.vstack(segs).astype(np.float32))
    return [(s-[x,y])/max(r,1e-6)*radius for s in segs]

# ------------------------------------------------------------------ marco común
class Frame:
    def __init__(self,cfg):
        self.cfg=cfg
        u=np.linspace(0,1,H)[:,None,None]
        g=np.array([255,255,255])*(1-u)+np.array([222,237,253])*u+np.random.default_rng(1).uniform(-.5,.5,(H,1,1))
        im=Image.fromarray(np.clip(np.repeat(g,W,1),0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
        logo=Image.open(io.BytesIO(base64.b64decode(LOGO_B64))).convert('RGBA')
        logo=logo.resize((290,round(290*logo.height/logo.width)),Image.LANCZOS); im.paste(logo,(64,86),logo)
        D=96; S=4
        if cfg.get('foto') and os.path.exists(cfg['foto']):
            from PIL import ImageOps
            av=ImageOps.exif_transpose(Image.open(cfg['foto'])).convert('RGB'); av=ImageOps.fit(av,(D*S,D*S))
        else:
            av=Image.new('RGB',(D*S,D*S),BLUE)
            ImageDraw.Draw(av).text((D*S/2,D*S/2),''.join(w[0] for w in cfg['nombre'].split()[:2]).upper(),font=font('k',40*S),fill='white',anchor='mm')
        mk=Image.new('L',(D*S,D*S),0); ImageDraw.Draw(mk).ellipse((0,0,D*S-1,D*S-1),fill=255)
        im.paste(av.resize((D,D),Image.LANCZOS),(W-64-D,88),mk.resize((D,D),Image.LANCZOS))
        s=34
        while d.textlength(cfg['nombre'],font=font('b',s))>480: s-=1
        d.text((W-64-D-22,136),cfg['nombre'],font=font('b',s),fill=INK,anchor='rm')
        tsize=46
        while d.textlength(cfg.get('titulo') or f"MI AÑO {cfg['anio']}",font=font('k',tsize))>760 and tsize>26: tsize-=1
        d.text((64,264),cfg.get('titulo') or f"MI AÑO {cfg['anio']}",font=font('k',tsize),fill=BLUE,anchor='ls')
        d.line((64,1532,W-150,1532),fill=(190,214,244),width=2)
        foot="nordicwalkingdealer.com"
        d.text((64,1584),foot,font=font('b',30),fill=BLUE,anchor='ls')
        if cfg.get('codigo'):
            d.text((64+d.textlength(foot,font=font('b',30))+24,1584),"código "+cfg['codigo'],font=font('b',30),fill=ORANGE,anchor='ls')
        self.bg=np.array(im)
        y=np.arange(AH); m=(np.clip(np.minimum(y/90,(AH-1-y)/90),0,1)*255).astype(np.uint8)
        self.mask=cv2.merge([np.repeat(m[:,None],W,1)]*4)
    def compose(self,art,glow,v,month,label,texts=()):
        img=self.bg.copy(); roi=img[AY:AY+AH]
        for L in (cv2.resize(cv2.GaussianBlur(arr(glow),(0,0),3),(W,AH)),arr(art)):
            L=cv2.multiply(L,self.mask,scale=1/255)
            inv=cv2.cvtColor(255-L[:,:,3],cv2.COLOR_GRAY2RGB)
            roi[:]=cv2.add(cv2.multiply(roi,inv,scale=1/255),cv2.cvtColor(L,cv2.COLOR_BGRA2RGB))
        im=Image.fromarray(img); d=ImageDraw.Draw(im)
        mi=self.cfg['unidades']=='mi'
        num=lambda x,n=0: f"{x:,.{n}f}".replace(',','X').replace('.',',').replace('X','.')
        d.text((W-64,264),MON[month-1],font=font('k',46),fill=INK,anchor='rs')
        if label and label[3]>0:
            name,sub,big,al=label; col=ORANGE if big else INK
            lay=Image.new('RGBA',(W,130),(0,0,0,0)); ld=ImageDraw.Draw(lay); s=50
            while ld.textlength(name,font=font('k',s))>940: s-=2
            a=int(255*al)
            ld.text((540,56),name,font=font('k',s),fill=col+(a,),anchor='ms')
            ld.text((540,108),sub,font=font('s',32),fill=INK+(a,),anchor='ms')
            im.paste(lay,(0,1140),lay)
        big=num(v[0]/(1609.344 if mi else 1000),self.cfg.get('_dec',0)); wf=font('w',150); unit='mi' if mi else 'km'
        x=540-(d.textlength(big,font=wf)+18+d.textlength(unit,font=font('w',60)))/2
        d.text((x,1400),big,font=wf,fill=INK,anchor='ls')
        d.text((x+d.textlength(big,font=wf)+18,1400),unit,font=font('w',60),fill=ORANGE,anchor='ls')
        col3=(num(int(v[3]+1e-6)),self.cfg.get("_cuenta","ACTIVIDADES")); tiempo=f"{num(v[1]/3600)} h"
        if self.cfg.get('_una'):
            e=int(v[1]); tiempo=f"{e//3600}:{e%3600//60:02d}:{e%60:02d}"
            pace=int(v[1]/max(v[0]/(1609.344 if mi else 1000),.001)) if v[0]>50 else 0
            col3=(f"{pace//60}:{pace%60:02d}" if pace else "–", "RITMO /"+('mi' if mi else 'km'))
        for cx,val,lab in ((190,tiempo,"TIEMPO"),(515,f"{num(v[2]*(3.28084 if mi else 1))} {'ft' if mi else 'm'}","DESNIVEL +"),(840,)+col3):
            d.text((cx,1474),val,font=font('k',44),fill=BLUE,anchor='ms')
            d.text((cx,1510),lab,font=font('s',22),fill=GREY,anchor='ms')
        if texts:
            lay=Image.new('RGBA',(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
            for x,y,txt,col,al,size,maxw in texts:
                while ld.textlength(txt,font=font('b',size))>maxw and size>12: size-=1
                ld.text((x,y),txt,font=font('b',size),fill=col+(int(255*al),),anchor='ms')
            im.paste(lay,(0,0),lay)
        return np.array(im)

def card(it,t_in,al):
    r=it['race']; m,d=int(it['day'][5:7]),int(it['day'][8:]); e=int(it['el'])
    hms=f"{e//3600}:{e%3600//60:02d}:{e%60:02d}" if e>=3600 else f"{e//60}:{e%60:02d}"
    tag=r.get('etiqueta','')
    return (r['nombre'],(tag.upper()+'  ·  ' if tag else '')+f"{d} {MON[m-1]}  ·  {it['v'][0]/1000:.2f} km  ·  {hms}".replace('.',','),r.get('principal',False),al)

# ------------------------------------------------------------------ 1. CÍRCULO
class Circulo:
    DUR=24.0; END=19.5; DRAW=1.5; FADE=0.7; PULSE=20.4
    def __init__(self,items):
        self.it=items; n=len(items); rng=np.random.default_rng(7)
        self.q=[[s*rng.uniform(.9,1)+[CX,CY] for s in normalise(i,405)] for i in items]
        self.DRAW=max(1.5,min(8.0,16/n)); self.start=np.linspace(0.2,self.END-self.DRAW,n)
        self.base,self.bc=surf(W,AH); self.bc.translate(0,-AY); self.done=0
        self.stills=[2.0,10.0,self.PULSE+0.1,23.9]; self.hits=[(self.PULSE,True)]; self.build=self.PULSE
    def __call__(self,t):
        n=len(self.it); alpha=min(0.55,max(0.14,30/max(n,1)))
        while self.done<n and t>=self.start[self.done]+self.DRAW+self.FADE:
            stroke(self.bc,self.q[self.done],BLUE,alpha,1.4); self.done+=1
        art,c=surf(W,AH); gl,g=surf(W//4,AH//4); g.scale(.25,.25); g.translate(0,-AY)
        p=0
        if t>=self.PULSE:
            x=t-self.PULSE; p=x/0.1 if x<0.1 else max(0,1-(x-0.1)/1.5)**1.6
        s=1+0.035*p
        c.save(); c.translate(CX,CY-AY); c.scale(s,s); c.translate(-CX,-(CY-AY)); c.set_source_surface(self.base,0,0); c.paint()
        if p>0:
            c.set_operator(cairo.OPERATOR_ATOP); c.set_source_rgba(*[x/255 for x in ORANGE],p); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        c.restore()
        if p>0:
            for q in self.q: stroke(g,q,ORANGE,0.03*p,16)
        c.translate(0,-AY)
        prog=np.clip((t-self.start)/self.DRAW,0,1)
        for i in range(self.done,n):
            if prog[i]<=0 or not self.q[i]: continue
            q,tip=cut(self.q[i],ss(0,1,prog[i])); u=min(max((t-self.start[i]-self.DRAW)/self.FADE,0),1)
            col=[o*(1-u)+b*u for o,b in zip(ORANGE,BLUE)]
            stroke(c,q,col,0.95*(1-u)+alpha*u,2.8*(1-u)+1.4*u); stroke(g,q,ORANGE,0.4*(1-u)*min(1,60/max(n,1)+.35),11)
            if prog[i]<1: dot(c,tip,9,ORANGE,.35); dot(c,tip,3.5,(255,250,240),1)
        v=sum((i['v']*p_ for i,p_ in zip(self.it,prog)),np.zeros(4))
        if prog[-1]>=1: v=sum(i['v'] for i in self.it)
        cur=max(int((prog>0).sum())-1,0)
        return art,gl,v,self.it[cur]['month'],None

# ------------------------------------------------------------------ 2. RECORRIDO
class Recorrido:
    DUR=24.0; OUT=20.0
    def __init__(self,items):
        self.it=items; G=[i for i,x in enumerate(items) if x['ll']]
        if not G: sys.exit("Este vídeo necesita al menos una actividad con GPS.")
        home=np.median([np.vstack(items[i]['ll']).mean(0) for i in G],0); K=math.cos(math.radians(home[0]))
        self.R={}
        for i in G:
            q=[np.c_[(p[:,1]-home[1])*K*111.32,-(p[:,0]-home[0])*111.32] for p in items[i]['ll']]
            c=np.vstack(q).mean(0); r=np.hypot(*c); nc=c/(r+1e-9)*2.0*math.log1p(r/2.0)   # acerca lo lejano
            self.R[i]=np.vstack(q)-c+nc
        self.cen={i:q.mean(0) for i,q in self.R.items()}
        self.rad={i:np.hypot(*(q-self.cen[i]).T).max() for i,q in self.R.items()}
        hero={i for i in G if items[i]['race']}
        for j in np.linspace(0,len(G)-1,min(28,len(G))).round().astype(int):
            if len(hero)<min(28,len(G)): hero.add(G[j])
        self.HI=HI=sorted(hero)
        w=np.array([(1.6 if items[i]['race'].get('principal') else 1.1) if items[i]['race'] else 0.55 for i in HI]); self.dur=w/w.sum()*self.OUT
        self.st=st=np.r_[0,np.cumsum(self.dur)]
        path=[];tm=[];last=None;ld=np.array([0,1.])
        for k,i in enumerate(HI):
            r=self.R[i]; L=np.r_[0,np.cumsum(np.hypot(*np.diff(r,axis=0).T))]; s=np.linspace(0,L[-1],260)
            q=np.c_[np.interp(s,L,r[:,0]),np.interp(s,L,r[:,1])]; lead=0.3*self.dur[k]
            if last is None: last=q[0]-[0,2.5]
            d1=q[8]-q[0]; d1/=np.linalg.norm(d1)+1e-9; b=max(np.linalg.norm(q[0]-last)*.4,.25); u=np.linspace(0,1,120)[:,None]
            con=(1-u)**3*last+3*(1-u)**2*u*(last+ld*b)+3*(1-u)*u**2*(q[0]-d1*b)+u**3*q[0]
            path+=[con[:-1],q[:-1]]; tm+=[np.linspace(st[k],st[k]+lead,120)[:-1],np.linspace(st[k]+lead,st[k+1],260)[:-1]]
            last=q[-1]; ld=q[-1]-q[-9]; ld=ld/(np.linalg.norm(ld)+1e-9)
        self.path=path=np.vstack(path); self.tm=tm=np.concatenate(tm)
        NF=int(self.DUR*FPS); tt=self.tt=np.minimum(np.arange(NF)/FPS,self.OUT-.001)
        at=lambda x: np.c_[np.interp(x,tm,path[:,0]),np.interp(x,tm,path[:,1])]
        def sm(a,s):
            r=int(3*s); k=np.exp(-.5*(np.arange(-r,r+1)/s)**2); return np.convolve(np.pad(a,r,mode='edge'),k/k.sum(),'valid')
        self.head=at(tt); v=at(tt+.16)-at(tt-.16)
        self.rot=-math.pi/2-sm(np.unwrap(np.arctan2(sm(v[:,1],9),sm(v[:,0],9))),8)
        view=np.array([math.log(np.clip(self.rad[HI[min(np.searchsorted(st,x,'right')-1,len(HI)-1)]]*1.45,.8,7)) for x in tt])
        self.S=420/np.exp(sm(view,9))
        allq=np.vstack(list(self.R.values())); lo,hi=allq.min(0),allq.max(0)
        self.fc=(lo+hi)/2; self.FS=min(940/max(hi[0]-lo[0],.1),760/max(hi[1]-lo[1],.1))
        self.V=np.array([i['v'] for i in items]); self.CUM=np.r_[np.zeros((1,4)),np.cumsum(self.V,0)]
        big=[k for k,i in enumerate(HI) if items[i]['race']]
        self.stills=[1.5]+[float(st[k]+.75*self.dur[k]) for k in (big+[len(HI)//2])[:2]]+[23.5]
        self.hits=[(float(st[k]),bool(items[HI[k]]['race'].get('principal'))) for k in big]+[(self.OUT,True)]; self.build=self.OUT
    def __call__(self,t):
        f=min(int(round(t*FPS)),len(self.tt)-1); n=len(self.it); HI=self.HI; st=self.st
        out=ss(self.OUT,self.OUT+2,t); k=min(np.searchsorted(st,self.tt[f],'right')-1,len(HI)-1); i=HI[k]
        frac=(self.tt[f]-st[k])/self.dur[k]; prev=HI[k-1] if k else 0; cur=prev+(i-prev)*min(frac/.6,1)
        if t>=self.OUT: cur=cur+(n-1-cur)*ss(self.OUT,self.OUT+.8,t)
        s=math.exp(math.log(self.S[f])*(1-out)+math.log(self.FS)*out)
        a=self.rot[f]; a-=2*math.pi*round(a/(2*math.pi)); a*=1-out
        M=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])*s
        center=self.head[f]*(1-out)+self.fc*out; anchor=np.array([CX,CY])
        T=lambda q:(q-center)@M.T+anchor
        art,c=surf(W,AH); c.translate(0,-AY); gl,g=surf(W//4,AH//4); g.scale(.25,.25); g.translate(0,-AY)
        recent={h:j for j,h in enumerate(HI[:k][::-1])}
        for j,r_ in self.R.items():
            if j>int(cur) or (j==i and t<self.OUT) or np.hypot(*(self.cen[j]-center))-self.rad[j]>900/s: continue
            r=recent.get(j); q=[T(r_)]
            if r is not None and r<3 and out<1: stroke(c,q,BLUE,(.9-.18*r)*(1-out)+.4*out,(5-r)*(1-out)+1.8*out)
            else: stroke(c,q,BLUE,.45+.1*out,1.8)
        fade=1-ss(self.OUT,self.OUT+1.2,t)
        if fade>0:
            tip=np.searchsorted(self.tm,self.tt[f]); q=T(np.vstack([self.path[max(tip-700,0):tip],self.head[f]]))[::-1]
            d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; x=np.arange(0,min(d[-1],650),5.0)
            if len(x)>1:
                q=np.c_[np.interp(x,d,q[:,0]),np.interp(x,d,q[:,1])]
                for j in range(11,-1,-1):
                    m=(x>=j*640/12-6)&(x<=(j+1)*640/12+6); stroke(c,[q[m]],ORANGE,(1-j/12)**.7*fade,17-j*.55)
                stroke(g,[q[x<380]],ORANGE,.35*fade,40)
            dot(c,T(self.head[f:f+1])[0],13,INK,fade)
        j=min(int(cur),n-1); v=self.CUM[j]+self.V[j]*(cur-j if cur<n-1 else 1)
        if t>=self.OUT+.8: v=self.CUM[n]
        label=None
        for kk in range(k,-1,-1):
            h=HI[kk]; t0=st[kk]+.15*self.dur[kk]
            if self.it[h]['race'] and t>=t0:
                if t<t0+max(self.dur[kk]*1.25,1.2) and t<self.OUT: label=card(self.it[h],t0,min((t-t0)/.12,1))
                break
        return art,gl,v,self.it[min(int(round(cur)),n-1)]['month'],label

# ------------------------------------------------------------------ 3. GLOBO
def fib(n):
    i=np.arange(n)+.5; y=1-2*i/n; r=np.sqrt(1-y*y); p=i*2.399963
    return np.c_[r*np.cos(p),y,r*np.sin(p)]
class Globo:
    def __init__(self,items):
        self.it=items; N=len(items); rng=np.random.default_rng(5)
        self.RI=RI=[i for i,x in enumerate(items) if x['race']]
        self.hold=[2.3 if items[i]['race'].get('principal') else 1.6 for i in RI]
        gaps=np.diff([0]+RI+[N-1]).astype(float); gaps=np.maximum(gaps,0)
        free=8.5 if RI else 12.0; seg=.35+(free-.35*len(gaps))*gaps/max(gaps.sum(),1)
        if not RI: seg=np.array([free])
        self.TG=float(sum(seg)+sum(self.hold)); self.PULSE=self.TG+3.5; self.LOOP=self.TG+5.5; self.DUR=self.TG+8.5
        KT=[0.];KC=[-7.];self.arr=[];t=0
        for k,i in enumerate(RI):
            t+=seg[k]; self.arr.append(float(t)); KT.append(t); KC.append(i-6); t+=self.hold[k]; KT.append(t); KC.append(i-5.85)
        KT.append(self.TG); KC.append(N-7); self.KT,self.KC=KT,KC
        self.q=[normalise(i,300) for i in items]
        self.off=[np.zeros(2) if i['race'] else rng.uniform(-1,1,2)*[150,120] for i in items]
        dirs=fib(max(N,2))[rng.permutation(max(N,2))]
        for k,i in enumerate(RI):                     # las carreras, delante
            lo=math.radians(((k*137.5)%110)-55); la=math.radians(45-90*(k+.5)/len(RI))
            dirs[i]=[math.cos(la)*math.sin(lo),math.sin(la),math.cos(la)*math.cos(lo)]
        self.s=[]
        for i,x in enumerate(items):
            d=dirs[i]; e1=np.cross([0,1,0],d); e1=e1/(np.linalg.norm(e1)+1e-9); e2=np.cross(d,e1); ang=.21 if x['race'] else min(.6,max(.33,5/math.sqrt(N)))
            out=[]
            for q in self.q[i]:
                p=d+(q[:,:1]/300*e1-q[:,1:]/300*e2)*ang; out.append(p/np.linalg.norm(p,axis=1,keepdims=True)*(1.015 if x['race'] else 1))
            self.s.append(out)
        mid=self.arr[len(self.arr)//2]+1.2 if RI else self.TG*.7
        self.stills=[self.TG*.25,float(mid),self.TG+2.6,self.PULSE+.12]
        self.hits=[(a,bool(items[i]['race'].get('principal'))) for a,i in zip(self.arr,RI)]+[(self.PULSE,True)]; self.build=self.TG
    def cam(self,t):
        KT,KC=self.KT,self.KC; j=min(max(np.searchsorted(KT,t,'right')-1,0),len(KT)-2); u=min(max((t-KT[j])/max(KT[j+1]-KT[j],1e-6),0),1)
        if j%2==0: u=u*u*(3-2*u)
        return KC[j]+(KC[j+1]-KC[j])*u
    def proj(self,i,dz): return [np.array([CX,CY])+(q+self.off[i])*6/dz for q in self.q[i]]
    def flight(self,c_,c,others,skip,speed):
        for i in range(len(self.it)-1,-1,-1):
            dz=i-c_
            if dz<.7 or dz>34 or i==skip: continue
            a=(.1+.5*ss(34,9,dz))*others*ss(.7,1.8,dz); w=min(1.2+7/dz,7)
            blur=ss(8,1.2,dz)*min(speed/40,1)
            if blur>.08:
                for j in range(4): stroke(c,self.proj(i,max(dz+j*speed*.012,.7)),BLUE,a*(.5 if not j else .22),w*(1+j*.3))
            else: stroke(c,self.proj(i,dz),BLUE,a,w)
    def sphere(self,p,t,scale):
        a=.16*math.sin((t-self.TG-2.7)*.55); x=p[:,0]*math.cos(a)+p[:,2]*math.sin(a); z=-p[:,0]*math.sin(a)+p[:,2]*math.cos(a)
        k=355*scale*(1+.12*z)/1.04
        return np.c_[CX+x*k,CY-p[:,1]*k],z.mean()
    def globe(self,t,m,c,g,scale,fade,pulse):
        N=len(self.it)
        for i in sorted(range(N),key=lambda i:self.it[i]['race'] is not None):
            if not self.s[i]: continue
            segs=[];z=0
            for p in self.s[i]:
                q,z=self.sphere(p,t,scale); segs.append(q)
            if m<1:
                mm=ss(0,1,m*1.35-.35*i/N); segs=[f+(q-f)*mm for f,q in zip(self.proj(i,6+(N-1-i)*.12),segs)]
            front=ss(-.5,.7,z)
            if self.it[i]['race']:
                a=(.3+.7*front)*fade; stroke(c,segs,ORANGE,a,4.2*max(1,scale*.6)); stroke(g,segs,ORANGE,a*.5,13+10*pulse)
            else:
                a=(.08+.4*front)*m+.12*(1-m); stroke(c,segs,BLUE,(a+(.9-a)*pulse*front)*fade,1.3+1.3*pulse)
                if pulse>0: stroke(g,segs,BLUE,.25*pulse*front*fade,9)
    def __call__(self,t):
        N=len(self.it); TG,PU,LO,DUR=self.TG,self.PULSE,self.LOOP,self.DUR
        art,c=surf(W,AH); c.translate(0,-AY); gl,g=surf(W//4,AH//4); g.scale(.25,.25); g.translate(0,-AY)
        total=sum(i['v'] for i in self.it); label=None
        if t<TG:
            cm=self.cam(t); speed=max(0,(self.cam(t+1/30)-cm)*30); k=None; fa=0
            for j,a in enumerate(self.arr):
                if a-.15<=t<a+self.hold[j]+.12: k=j; fa=ss(a-.15,a+.15,t)*(1-ss(a+self.hold[j]-.15,a+self.hold[j]+.12,t))
            i=self.RI[k] if k is not None else None
            self.flight(cm,c,1-.9*fa,i,speed)
            if i is not None:
                q,tip=cut(self.proj(i,max(i-cm,3)),ss(self.arr[k]-.1,self.arr[k]+.8,t)) if self.q[i] else ([],None)
                stroke(c,q,ORANGE,fa,9); stroke(g,q,ORANGE,.7*fa,26)
                if tip is not None: dot(c,tip,15,ORANGE,.4*fa); dot(c,tip,6,(255,250,240),fa)
                label=card(self.it[i],0,fa)
            da=(1-fa)*(1-ss(TG-.6,TG-.1,t))
            if da>.01:
                tail=50+min(speed*2.2,90); stroke(c,[np.array([[CX,1000],[CX,1000+tail]])],ORANGE,.5*da,9)
                dot(c,(CX,1000),19,ORANGE,.35*da); dot(c,(CX,1000),9,ORANGE,da)
            cnt=[min(max(cm+7-j,0),1) for j in range(N)]
            v=sum((self.it[j]['v']*cnt[j] for j in range(N) if cnt[j]>0),np.zeros(4))
            if cnt[-1]>=1: v=total
            month=self.it[min(max(int(round(cm+6)),0),N-1)]['month']
        elif t<LO:
            m=ss(TG,TG+2,t); x=t-PU; p=(x/.1 if x<.1 else max(0,1-(x-.1)/1.6)**1.5) if x>=0 else 0
            self.globe(t,m,c,g,1+.06*p,1,p); v=total; month=self.it[-1]['month']
        else:
            u=ss(LO,DUR-1/FPS,t); fade=1-ss(.25,.75,u)
            if fade>0: self.globe(t,1,c,g,1+7*u*u,fade,0)
            if u>.35:
                self.flight(-7-14*(1-ss(.35,1,u)),c,ss(.35,.85,u),None,0)
                dot(c,(CX,1000),19,ORANGE,.35*ss(.7,1,u)); dot(c,(CX,1000),9,ORANGE,ss(.7,1,u))
            v=total*(1-u); month=self.it[-1]['month'] if u<.5 else self.it[0]['month']
        return art,gl,v,month,label

# ------------------------------------------------------------------ 4. SOLO CARRERAS
class Carreras:
    def __init__(self,items):
        self.it=R=[i for i in items if i['race']]; n=len(R)
        if not n: sys.exit("Este vídeo necesita al menos una carrera en 'carreras' con actividad en Strava ese día.")
        d=np.array([2.2 if i['race'].get('principal') else 1.6 for i in R]); d*=min(1,24/d.sum())
        self.d=d; self.st=0.4+np.r_[0,np.cumsum(d)]; self.TE=float(self.st[-1]); self.DUR=self.TE+5.0; self.PULSE=self.TE+2.5
        self.q=[normalise(i,1.0) for i in R]
        per=max(6,math.ceil(n/2)); w=960/per
        self.mini=[(60+w*(k%per+.5),850+130*(k//per),min(w*.38,55)) for k in range(n)]
        cols=min(n,4 if n>9 else 3 if n>4 else 2); rows=math.ceil(n/cols); cw,ch=960/cols,700/rows; self.cw=cw
        r=max(min(cw*.40,(ch-66)*.5),20); self.grid=[]
        for k in range(n):
            row=k//cols; inrow=min(cols,n-row*cols)
            x=540+(k%cols-(inrow-1)/2)*cw; y=370+ch*row+r+4
            self.grid.append((x,y,r))
        V=np.array([[i['v'][0],i['el'],i['v'][2],1.] for i in R]); self.V=V
        big=[k for k,i in enumerate(R) if i['race'].get('principal')]
        pick=(big+[0,n//2])[:2]
        self.stills=[float(self.st[0]+d[0]*.7)]+[float(self.st[k]+d[k]*.7) for k in sorted(pick)]+[self.TE+3]
        self.hits=[(float(self.st[k]),bool(i['race'].get('principal'))) for k,i in enumerate(R)]+[(self.TE+1.0,True)]; self.build=self.TE+1.0
    def put(self,k,x,y,r): return [s*r+[x,y] for s in self.q[k]]
    def __call__(self,t):
        art,c=surf(W,AH); c.translate(0,-AY); gl,g=surf(W//4,AH//4); g.scale(.25,.25); g.translate(0,-AY)
        n=len(self.it); v=np.zeros(4); label=None; month=self.it[0]['month']; texts=[]
        m=ss(self.TE,self.TE+1.2,t)
        for k,it in enumerate(self.it):
            u=t-self.st[k]; D=self.d[k]
            if u<0: continue
            v+=self.V[k]*ss(0,.65*D,u); month=it['month']
            mx,my,mr=self.mini[k]
            if u<D:
                a=ss(D-.4,D,u); x=540+(mx-540)*a; y=555+(my-555)*a; r=200+(mr-200)*a
                q,tip=cut(self.put(k,x,y,r),ss(0,.65*D,u)) if self.q[k] else ([],None)
                stroke(c,q,ORANGE,1,9-6*a); stroke(g,q,ORANGE,.6*(1-a),26)
                if tip is not None and u<.65*D: dot(c,tip,14,ORANGE,.4); dot(c,tip,6,(255,250,240),1)
                label=card(it,0,min(u/.15,1)*(1-ss(D-.15,D,u)))
            else:
                gx,gy,gr=self.grid[k]; col=ORANGE if it['race'].get('principal') else BLUE
                q=self.put(k,mx+(gx-mx)*m,my+(gy-my)*m,mr+(gr-mr)*m) if self.q[k] else []
                stroke(c,q,col,1,3+1.5*m); stroke(g,q,col,.3*m,14)
        al=ss(self.TE+.9,self.TE+1.6,t)
        if al>0:
            for k,it in enumerate(self.it):
                x,y,r=self.grid[k]; R=it['race']
                texts.append((x,y+r+30,R['nombre'],ORANGE if R.get('principal') else INK,al,24,self.cw-12))
                if R.get('etiqueta'): texts.append((x,y+r+54,R['etiqueta'].upper(),GREY,al,17,self.cw-12))
        return art,gl,v,month,label,texts

# ------------------------------------------------------------------ 5. UNA ACTIVIDAD
class Actividad:
    DUR=15.0; T0=0.5; T1=11.0; PULSE=11.5
    def __init__(self,items,titulo=None):
        ll=[p for i in items for p in i['ll']]
        if not ll: sys.exit("Esa actividad no tiene recorrido GPS.")
        self.v=sum(i['v'] for i in items); self.it=items
        self.q=normalise(dict(ll=ll),370)
        self.q=[s+[CX,CY] for s in self.q]
        i=items[0]; e=int(sum(x['el'] for x in items)); m,d=int(i['day'][5:7]),int(i['day'][8:])
        self.name=(i['race'] or {}).get('nombre') or i['name']
        self.sub=f"{d} {MON[m-1]} {i['day'][:4]}"; self.month=m
        self.stills=[2.0,7.0,self.PULSE+.1,14.5]; self.hits=[(self.T0,False),(self.PULSE,True)]; self.build=self.PULSE
    def __call__(self,t):
        art,c=surf(W,AH); c.translate(0,-AY); gl,g=surf(W//4,AH//4); g.scale(.25,.25); g.translate(0,-AY)
        f=ss(self.T0,self.T1,t); x=t-self.PULSE
        p=0 if x<0 else (x/.1 if x<.1 else max(0,1-(x-.1)/1.5)**1.6)
        stroke(c,self.q,BLUE,.16,4)
        q,tip=cut(self.q,f)
        if f>0:
            stroke(c,q,ORANGE,1,9+5*p); stroke(g,q,ORANGE,.45+.4*p,26+20*p)
            if f<1: dot(c,tip,22,ORANGE,.35); dot(c,tip,10,INK,1)
        v=self.v*f; v[3]=1
        return art,gl,v,self.month,(self.name,self.sub,False,ss(.2,.8,t))

# ------------------------------------------------------------------ sonido y salida
def sound(path,dur,hits,build):
    sr=48000; n=int(sr*dur); M=np.zeros(n); rng=np.random.default_rng(4)
    tt=lambda d:np.arange(int(d*sr))/sr
    def add(t,x,g=1.):
        i=max(int(t*sr),0); x=x[:max(0,n-i)]; M[i:i+len(x)]+=g*x
    kick=lambda:(lambda t:np.sin(2*np.pi*(48*t+2.2*(1-np.exp(-t*30))))*np.exp(-t*14))(tt(.3))
    def tone(f,d,dec):
        t=tt(d); return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*dec)*np.minimum(t/.01,1)
    def pad(fs,d):
        t=tt(d); return sum(np.sin(2*np.pi*f*t) for f in fs)*np.minimum(t/.4,1)*np.clip((d-t)/.4,0,1)
    ch=[[220,261.6,329.6],[174.6,220,261.6],[261.6,329.6,392],[196,246.9,293.7]]
    for k in range(int(dur//2)+1):
        c=ch[k%4]; add(2*k,pad(c,2.2),.045); add(2*k,pad([c[0]/2],2.2),.08)
        for j in range(8):
            t=2*k+j*.25
            if t<build: add(t,tone(c[[0,1,2,1][j%4]]*2,.25,14),.05)
    for b in range(1,int(build*2)-1):
        add(b*.5,kick(),.4); add(b*.5+.25,np.diff(rng.standard_normal(int(.06*sr)+1))*np.exp(-tt(.06)*80),.07)
    for a,big in hits:
        add(a,kick(),.8 if big else .6)
        for f in ([440,554.4,659.3] if big else [659.3]): add(a,tone(f,1.3,3),.1 if big else .07)
    add(build-1.5,np.diff(rng.standard_normal(int(1.5*sr)+1))*(tt(1.5)/1.5)**3,.12)
    a,_=hits[-1]; t=tt(3); add(a,np.sin(2*np.pi*(42*t+3*(1-np.exp(-t*12))))*np.exp(-t*1.6),.9)
    M*=np.minimum(np.arange(n)/sr/.05,1)*np.clip((dur-np.arange(n)/sr)/.8,0,1)
    M=np.tanh(M*1.1); M*=.89/np.abs(M).max()
    w=wave.open(path,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((M*32767).astype(np.int16).tobytes()); w.close()

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--datos',nargs='+',required=True); ap.add_argument('--config',required=True)
    ap.add_argument('--video',choices=['circulo','recorrido','globo','carreras','actividad'],required=True); ap.add_argument('--fotogramas',action='store_true'); ap.add_argument('--salida',default='.')
    o=ap.parse_args()
    cfg=dict(nombre='',foto=None,codigo='',unidades='km',anio=2026,carreras=[]); cfg.update(json.load(open(o.config)))
    items=load(o.datos,cfg)
    if o.video=='carreras': cfg['_cuenta']='CARRERAS'
    if o.video=='actividad':
        cfg['_una']=True; cfg['_dec']=2
        if not cfg.get('titulo'): cfg['titulo']='MI ACTIVIDAD'
    falta=set(r['fecha'] for r in cfg['carreras'])-set(i['day'] for i in items if i['race'])
    if falta: print("AVISO: sin actividad en Strava el",', '.join(sorted(falta)))
    fr=Frame(cfg); V={'circulo':Circulo,'recorrido':Recorrido,'globo':Globo,'carreras':Carreras,'actividad':Actividad}[o.video](items)
    render=lambda t: fr.compose(*V(t))
    os.makedirs(o.salida,exist_ok=True); base=os.path.join(o.salida,f"Reel {o.video} {cfg['anio']}")
    tot=sum(i['v'] for i in items)
    if o.video=='carreras': tot=sum(V.V); print("Solo carreras (tiempo total, no en movimiento):")
    print(f"Totales: {tot[0]/1000:.1f} km | {tot[1]/3600:.1f} h | {tot[2]:.0f} m | {int(tot[3])} actividades | carreras {sum(1 for i in items if i['race'])}")
    if o.fotogramas:
        sheet=Image.new('RGB',(1470,660),'white')
        for k,t in enumerate(V.stills): sheet.paste(Image.fromarray(render(t)).resize((360,640),Image.LANCZOS),(k*370,10))
        sheet.save(base+' fotogramas.png'); print(base+' fotogramas.png'); return
    tmp=base+' tmp.mp4'
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','19','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
    N=int(round(V.DUR*FPS))
    cover=int(round((V.PULSE+.12)*FPS)) if hasattr(V,'PULSE') else N-1
    for n in range(N):
        im=render(n/FPS)
        if n==cover: Image.fromarray(im).save(base+' portada.png')
        ff.stdin.write(im.tobytes())
    ff.stdin.close()
    if ff.wait(): sys.exit("ffmpeg ha fallado")
    os.replace(tmp,base+' sin sonido.mp4')
    wav=base+'.wav'; sound(wav,N/FPS,V.hits,V.build)
    subprocess.run(['ffmpeg','-v','error','-y','-i',base+' sin sonido.mp4','-i',wav,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',base+' con sonido.mp4'],check=True)
    os.remove(wav); print("Listo:",base)
if __name__=='__main__': main()
