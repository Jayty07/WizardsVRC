"""What the world sounds like: loops for its places and for what's in them (each comes round again without a seam), voices for its monsters, a sound for each thing in the hubs that
makes one, and the dream it all begins with."""
import os
import re
import subprocess
import sys
import tempfile
import wave

import numpy as np
from scipy.signal import resample_poly

import lay as E
from where import AUDIO, OLD

SR = E.SR
MADE = {}               # what went into each: CREDITS.md is written from it


def save(folder, name, x):
    os.makedirs(os.path.join(AUDIO, folder), exist_ok=True); E.write(os.path.join(AUDIO, folder, name + '.wav'), x)


def rms(x):
    return float(np.sqrt((np.asarray(x) ** 2).mean()))


def log_of(text, parts):
    return dict(recipe=text, layers=[(m, kd, dict(md), [[int(i), float(sp)] for i, sp in lg]) for m, kd, md, lg in parts])


def find(*names):
    out=[]
    for n in names:
        q=[r for r in E.R if re.search(n,r['key'])]; assert q,n; out+=q
    return out
class Loop:
    """A stretch of sound that goes round: what's laid past its end comes in again at its start."""
    def __init__(s,name,seconds,seed): s.name,s.L,s.n=name,seconds,int(seconds*SR); s.x=np.zeros(s.n); s.rng=np.random.default_rng(seed); s.log=[]
    def put(s,y,t):
        i=int(t*SR)%s.n; y=y[:s.n]; k=min(len(y),s.n-i); s.x[i:i+k]+=y[:k]; s.x[:len(y)-k]+=y[k:]
    def bed(s,gain,*names,v=1.0,lo=90,hi=None,seg=6.0,xf=.7,swell=0.0):
        """A carpet of a few recordings, a stretch of one after a stretch of another, faded into each other."""
        P=find(*names); d=min(seg,max(1.2,min(r['dur'] for r in P)/v)); x=min(xf,d*.35); K=max(2,int(np.ceil(s.L/(d-x)))); hop=s.L/K; d=hop+x; out=Loop('',s.L,1)
        for k in range(K):
            r=P[k%len(P)]; y=E.take(r['id'],v); s.log.append([r['id'],v]); y=y if len(y)>=int(d*SR) else np.tile(np.concatenate([y,y[::-1]]),int(np.ceil(d*SR/len(y)/2))+1); a=int(s.rng.integers(0,max(1,len(y)-int(d*SR)))); y=y[a:a+int(d*SR)]; y=E.high(y,lo) if lo else y; y=E.low(y,hi) if hi else y; y=y/(np.sqrt((y**2).mean())+1e-9); m=int(x*SR); w=np.sin(np.linspace(0,np.pi/2,m)); y[:m]*=w; y[-m:]*=w[::-1]; out.put(y,k*hop)
        t=np.arange(s.n)/s.n*2*np.pi; g=1+swell*(.6*np.sin(2*t+s.rng.uniform(0,6))+.4*np.sin(3*t+s.rng.uniform(0,6))); s.x+=out.x*g*gain; return s
    def some(s,count,gain,*names,v=(.94,1.06),wet=.0,hi=None,lo=None,most=4.0,at=None,room=1.4,one=False):
        """So many of them, here and there."""
        P=find(*names); T=[]; 
        while len(T)<count and at is None:
            t=s.rng.uniform(0,s.L); 
            if all(min(abs(t-u),s.L-abs(t-u))>s.L/count*.45 for u in T): T.append(t)
        for k,t in enumerate(at if at is not None else sorted(T)):
            r=P[int(s.rng.integers(len(P)))] if len(P)>1 else P[0]; q=s.rng.uniform(*v); f=E.first(r['id']); y=E.take(r['id'],q,max(0,f-.02),f+(.5 if one else most)*q); s.log.append([r['id'],round(float(q),3)]); y=E.fade(y,.003,min(.25,len(y)/SR*.3)); y=E.low(y,hi) if hi else y; y=E.high(y,lo) if lo else y; y=y/(E.env(y).max()+1e-9); y=E.room(y,wet,room,k) if wet else y; s.put(y*gain*s.rng.uniform(.6,1.0),t)
        return s
    def old(s,gain,hi=None):
        x=E.read(os.path.join(OLD,'Ambient',s.name+'.wav')); x=x/(np.sqrt((x**2).mean())+1e-9); x=np.resize(x,s.n); s.x+=(E.low(x,hi) if hi else x)*gain; return s
    def done(s):
        x=s.x-s.x.mean(); o=E.read(os.path.join(OLD,'Ambient',s.name+'.wav')); r=np.sqrt((o**2).mean()); x=x/np.sqrt((x**2).mean())*r; pk=np.abs(x).max()
        if pk>.92: x=.92*np.tanh(x/.92*1.02); 
        save('Ambient',s.name,x); MADE['Ambient/'+s.name]=dict(recipe='loop',layers=[('loop','',{},s.log)]); print('%-18s %.0fs rms %.1f pk %.2f bright %d'%(s.name,s.L,20*np.log10(np.sqrt((x**2).mean())),np.abs(x).max(),E.brightness(x)))
def ambient():
    A=lambda n,s=20.0,seed=0: Loop('Amb_'+n,s,seed+len(n)*7); f='esc:crackling_fire/'
    A('Fire',8.0).bed(1.0,'campfire-2','campfire-3',f+'1-17808-B',f+'5-189212',lo=160,seg=3.0,xf=.4).bed(.35,'campfire-1','spell_fire_0[1-4]',lo=60,hi=500,seg=3).done()
    A('TowerTorches').bed(1.0,f+'5-189212',f+'1-17808-B','campfire-3',lo=300,hi=3800,seg=4).bed(.5,'Furnace Fan',lo=70,hi=420,swell=.4).done()
    A('Water',8.0).bed(1.0,'loop_water_02','water_flow-3',lo=120,seg=5).bed(.5,'loop_water_01','water_flow-1',lo=300,seg=3).done()
    A('Sea').bed(1.0,'esc:sea_waves/5-208810-A','esc:sea_waves/2-133863','esc:sea_waves/4-182613-A','esc:sea_waves/4-204618',lo=70,seg=5,xf=1.5,swell=.35).some(4,1.6,'ocean_wave',wet=.1).some(3,.45,'seagull',v=(.9,1.05),wet=.7,hi=3800).done()
    A('Underwater').bed(1.0,'sfx100v2_loop_water_01','loop_water_02',v=.6,lo=50,hi=520,seg=6,swell=.3).bed(.6,'Air Vent',v=.7,lo=40,hi=260).some(7,1.5,'bubbles-1','loop_bubbles_1','burble_0','bubbles-4',v=(.6,.95),hi=1400,wet=.35,most=1.6).done()
    A('Breeze').bed(1.0,'Outside.wav','esc:wind/3-117504-B',lo=180,hi=2600,swell=.45).some(6,.8,'opengameart/leaves',v=(.8,1),hi=4500).some(5,.7,'esc:chirping_birds/4-187769','esc:chirping_birds/4-223125',wet=.4,lo=900,most=2.0).done()
    A('Forest').bed(1.0,'opengameart/forest-1','opengameart/forest-3','opengameart/forest-5',lo=250,seg=8,xf=1.5).bed(.45,'Outside.wav',lo=150,hi=1800,swell=.4).some(5,.9,'opengameart/leaves',v=(.8,1.0)).some(2,.8,'opengameart/bird-[1-4]',wet=.4,lo=700,most=2.5).some(1,.5,'item_wood_01',v=(1.3,1.31),wet=.5,at=[6.0,6.07,6.14,6.21,6.28,6.35,6.42,6.49]).done()
    A('NightDusk').bed(1.0,'opengameart/crickets-2','opengameart/crickets-1','esc:crickets/3-134802',lo=900,seg=7,xf=1.5).bed(.35,'Outside.wav',lo=120,hi=900,swell=.4).some(2,1.6,'freesound/owl',v=(.92,1.0),wet=.6,hi=2500,most=3.0).some(2,.6,'esc:frog',v=(.9,1),wet=.5,most=1.5).done()
    A('DesertWind').bed(1.0,'esc:wind/3-117504-B','esc:wind/5-179496-A','opengameart/wind-2',lo=100,seg=5,xf=1.6,swell=.5).bed(.35,'esc:wind/1-29532',lo=1500,hi=7000,xf=1.6,swell=.6).some(3,.5,'sfx100v2_stones',wet=.2).done()
    A('ColdWind').bed(1.0,'opengameart/wind-1','opengameart/wind-2','esc:wind/5-179496-B',lo=160,seg=5,xf=1.8,swell=.5).bed(.5,'esc:wind/1-29532',lo=1200,xf=1.6,swell=.5).some(3,.35,'opengameart/ice',v=(.6,.8),wet=.6).done()
    A('MesaStorm').bed(1.0,'esc:wind/3-117504-A','esc:wind/5-179496-A',lo=80,seg=5,xf=1.6,swell=.5).bed(.35,'esc:wind/1-29532',lo=1500,xf=1.6,swell=.5).some(3,3.4,'esc:thunderstorm/5-156999-[AE]','opengameart/thunder','esc:thunderstorm/4-161519',v=(.75,.9),wet=.4,most=5.0).done()
    A('Boomtown').bed(1.0,'esc:wind/3-117504-B','Outside.wav',lo=150,hi=2400,swell=.5).some(5,.9,'door_wood_creaks/(1|2|5)-',v=(.7,.85),wet=.25,most=1.2).some(1,.9,'opengameart/hammer-[35]',wet=.45,at=[3.0,3.5,4.0,4.55,12.2,12.7,13.2]).some(1,.9,'opengameart/horse',v=(.95,.96),wet=.5,at=[8.4]).some(2,.5,'opengameart/crow','freesound/chicken-1',wet=.5,most=1.5).some(1,.7,'opengameart/dog-1',wet=.6,at=[16.5]).done()
    A('Mine').bed(1.0,'Air Vent','Furnace Fan',lo=45,hi=320,swell=.35).some(11,1.6,'esc:water_drops','freesound/drip',wet=.9,v=(.8,1.2),one=True,room=2.0).some(1,1.2,'impactMining_00[03]',wet=.8,hi=2600,at=[4.0,4.9,5.8,6.7,14.0,14.9,15.8],room=1.8).some(2,1.0,'bfh1_rock_falling',wet=.6).some(2,.8,'door_wood_creaks',v=(.55,.7),wet=.5,most=1.4,hi=2200).done()
    A('Forge').bed(1.0,f+'5-189212','campfire-1','campfire-3',lo=90,seg=4).bed(.7,'generator-2','sfx100v2_loop_machine_01',v=.7,lo=50,hi=380).some(1,2.6,'opengameart/hammer-[45]','hammer_0[14]',wet=.35,at=[1.0,1.55,2.1,2.32,6.4,6.95,7.5,7.72,13.0,13.55,14.1,14.32]).some(2,2.0,'opengameart/clang-[13]',v=(.8,1),wet=.4,most=1.5).some(3,1.6,'opengameart/hiss-[24]','frying_sizzle-2',most=1.6,wet=.15).some(4,1.2,'esc:breathing/(1|3)',v=(.45,.55),hi=900,most=1.4).done()
    A('Casino').old(.8,2600).bed(.35,'opengameart/crowd-1',lo=220,hi=1300,v=.85).some(7,1.6,'chips-(handle|stack)','item_coins',wet=.15).some(4,1.3,'card-shuffle','card-fan','Riffle',wet=.1,most=1.4).some(3,1.5,'dice-throw','dice-shake',wet=.15).some(3,1.3,'KerChing1','cash-1','Bell3',wet=.25,most=1.4).some(3,.7,'jingles_STEEL0[2-6]',wet=.3).done()
    A('Railyard').bed(1.0,'esc:train/5-188945','esc:train/3-136451',lo=60,hi=900,seg=5,xf=1.4,swell=.4).bed(.45,'generator-2','loop_machine_03',lo=70,hi=1500).some(5,1.6,'opengameart/hiss','sfx100v2_air_01',v=(.6,.9),wet=.2).some(6,1.3,'metal_hit','impactMetal_heavy','clang-2',v=(.7,.95),wet=.45).some(1,1.6,'steam_whistle-2',v=(.8,.81),wet=.7,hi=2600,at=[11.0]).done()
    A('GhostTrain').bed(1.0,'esc:train/4-165845-A','esc:train/1-88409',lo=60,hi=1500,seg=5,xf=1.3).bed(.6,'TrainLoop[12]',lo=90,hi=2600,v=.85,seg=2.6,xf=.2).bed(.5,'opengameart/wind-1','esc:wind/5-179496-B',v=.8,lo=120,xf=1.6,swell=.6).some(1,1.7,'TrainWhistle1',v=(.8,.81),wet=.9,hi=2200,at=[7.0],room=2.4).some(2,.7,'wolf_howl',v=(.8,.9),wet=.9,hi=1800,most=3.5,room=2.4).done()


def ref(d,hits=(0,),half=None,rise=.004,seed=1):
    """A made-up old sound to lay recordings along: when it's struck, and how it dies."""
    r=np.random.default_rng(seed); n=int(d*SR); x=np.zeros(n); t=np.arange(n)/SR; half=half or d*.22
    for k,a in enumerate(hits):
        a,g=(a if isinstance(a,tuple) else (a,1.0)); u=t-a; x+=np.where(u>=0,np.minimum(1,np.maximum(0,u)/rise)*.5**(np.maximum(0,u)/half),0)*g*r.normal(size=n)
    return x/np.abs(x).max()*.75
def one(folder,name,d,text,hits=(0,),half=None,rise=.004,peak=.80):
    x=ref(d,hits,half,rise,len(name)); y,parts=E.make(name,text,x); y=y/np.abs(y).max()*peak; save(folder,name,y); MADE[folder+'/'+name]=log_of(text,parts); print('%-22s %-46s %.2fs loud %.1f  %s'%(folder[:4]+'/'+name,text,d,E.loud(y),' + '.join(E.BY[lg[0][0]]['name'].split('/')[-1][:28] if lg else 'orig' for m,kd,md,lg in parts)))
def voice(name,cast,hit,die,**k):
    for w,(d,text,*more) in zip(('Cast','Hit','Die'),(cast,hit,die)): one('Creatures',name+'_'+w,d,text,*(more or [(0,)]))
def creatures():
    voice('Rat',(.45,'cute^1.9+squeak^1.7!.4'),(.22,'cute^2.2'),(.75,'cute^1.6+squeak^1.4!.4'))
    voice('Newt',(.55,'frog^1.25'),(.28,'frog^1.5+squelch!.5'),(1.0,'frog^.9+~bubble!.5'))
    voice('Gator',(.95,'growl^.7+sizzle!.4'),(.35,'grunt^.7+splash!.4'),(1.4,'roar^.6+~bubble!.4'))
    voice('Moth',(.6,'*flap^1.4+bug^1.3!.6',(0,.12,.24,.36)),(.25,'bug^1.4+flap^1.5!.6'),(1.0,'*flap^1.1+bug^.9!.6',(0,.2,.45,.75)))
    voice('Wisp',(.8,'magic^1.2+breath^1.4!.3&.4'),(.4,'gem+pop^1.4!.6&.3'),(1.4,'magic^.7&.5+breath!.5'))
    voice('Crab',(.6,'*woodtap^1.3+*bug^1.2!.5',(0,.09,.22,.31,.44)),(.3,'woodcrack^1.4+squelch!.5'),(1.1,'*woodtap^1.1+woodcrack!.8+~bubble!.4',(0,.2,.34,.6,.9)))
    voice('Boar',(.8,'pig'),(.4,'pig^1.25+softhit!.5'),(1.4,'pig^.85+thud!.6@.6'))
    voice('Coyote',(.6,'dog^1.25'),(.3,'dog^1.5+punch!.4'),(1.5,'wolf^1.25&.25'))
    voice('Scorpion',(.65,'sizzle^1.2>1500+*click!.6',(0,.1,.2,.3,.4)),(.32,'bug^.9+woodcrack^1.2!.5'),(1.2,'bug^.7+*woodtap!.6',(0,.15,.4,.8)))
    voice('Hawk',(.9,'gull^1.25&.2'),(.35,'gull^1.5+flap!.5'),(1.3,'gull^.9&.2+*flap!.6',(0,.3,.65)))
    voice('Train',(1.4,'whistle^.95+~steam!.5'),(.7,'clang^.8+steam!.7'),(2.3,'~steam^.8+*metalfall!.8+boom!.5',(0,.3,.7,1.2,1.7)))
    voice('Hollow',(.95,'zombie^.9&.2'),(.38,'zombie^1.15'),(1.7,'zombie^.75&.3'))
    voice('Bones',(.75,'*coco^1.2+zombie^1.2!.5',(0,.08,.2,.27,.4,.5)),(.32,'*coco^1.1',(0,.06,.13)),(1.4,'*woodfall+*coco!.8',(0,.1,.18,.35,.5,.8,1.0)))
    voice('Imp',(.55,'cute^1.2+flame!.4'),(.24,'cute^1.5'),(1.0,'cute^.9+flame^.9!.4'))
    voice('Brute',(.65,'attack^.8'),(.36,'hurt^.8+punch!.5'),(1.5,'die^.75+thud!.6@.7'))
    voice('Hail',(1.0,'~wind^1.3+*ice!.6',(0,.2,.33,.6,.75)),(.42,'ice+whoosh!.7'),(1.6,'~wind^.9+glassbreak!.7'))
    voice('Jackpot',(1.0,'cash+*coins!.7',(0,.15,.3,.5,.7)),(.5,'*coins+clang!.6',(0,.1,.2)),(2.1,'*coins+*metalfall!.6+powerdown!.5',(0,.15,.3,.5,.8,1.0,1.3,1.6)))
def hub():
    H='Hub'
    one(H,'Switch',.16,'latch'); one(H,'Dart',.28,'woodhit^1.2+softhit^1.4!.6'); one(H,'Disc',.34,'*chips+woodtap!.5',(0,.12)); one(H,'Bonk',.55,'woodhit^.9+spring^1.1!.6'); one(H,'Fizz',.9,'sizzle+splash!.4')
    one(H,'LiftBubble',1.8,'~bubble^1.2+=chime!.6',(0,.35,.7),.5); one(H,'LiftSteam',2.2,'bell!.8+~steam^.8+clang^.8!.4@.5',(0,.5),.6); one(H,'LiftCage',2.2,'bell!.8+~machine!.7+ratchet!.5@.4',(0,.4),.7); one(H,'Burner',2.4,'~burner^.7+whoosh^.7!.5',(0,),.9,.15); one(H,'ZipLine',2.2,'~whirr^1.2+scrape^1.2!.5+bell!.4',(0,),.8,.1); one(H,'Fortune',2.4,'magic^.7&.5+portal^.7!.4&.4+*gem!.3',(0,.5,.9,1.4),.6)
    one(H,'Latch',.45,'*latch',(0,.18)); one(H,'Fanfare',1.6,'trumpet',(0,),.8); one(H,'Applause',2.6,'~applause',(0,),1.2,.2)
    # a win at four in a row: up the chord, on real bells
    b=find('MMRetro.*Bell3','MMRetro.*Bell5'); x=np.zeros(int(1.5*SR)); L=[]
    for t,m in ((0,79),(.11,83),(.22,86),(.36,91)):
        r=b[0]; s=440*2**((m-69)/12)/r['pitch']; y=E.fade(E.take(r['id'],s),.001,.2); i=int(t*SR); k=min(len(y),len(x)-i); x[i:i+k]+=y[:k]*(.8+.2*(m==91)); L.append([r['id'],round(s,3)])
    x=E.room(x,.25,.8)[:len(x)]; save('Hub','Win',E.fade(x/np.abs(x).max()*.8,.001,.2)); MADE['Hub/Win']=dict(recipe='up the chord on bells',layers=[('=','bell',{},L)])
def tune(name,seconds,notes,ids,low=None,gain=1.0,wet=.25):
    """A tune on real bells that comes round again: notes (when, which key, how loud)."""
    s=Loop(name,seconds,5); P=find(*ids)
    for t,m,v in notes:
        r=min(P,key=lambda r:abs(np.log2(440*2**((m-69)/12)/r['pitch']))); q=440*2**((m-69)/12)/r['pitch']; y=E.fade(E.take(r['id'],q),.001,.25); y=y/np.abs(y).max(); s.put(E.room(y,wet,1.0,m)*v*gain,t); s.log.append([r['id'],round(q,3)])
    return s
class Thing(Loop):
    def done(s,rms=.11):
        x=s.x-s.x.mean(); x=x/np.sqrt((x**2).mean())*rms; pk=np.abs(x).max(); x=.92*np.tanh(x/.92) if pk>.92 else x; save('Ambient',s.name,x); MADE['Ambient/'+s.name]=dict(recipe='loop',layers=[('loop','',{},s.log)]); print('%-18s %.0fs rms %.1f pk %.2f bright %d'%(s.name,s.L,20*np.log10(np.sqrt((x**2).mean())),np.abs(x).max(),E.brightness(x)))
def things():
    T=lambda n,s,seed=0: Thing('Amb_'+n,s,seed+len(n)*11); f='esc:crackling_fire/'
    T('Grotto',16).bed(1.0,'loop_water_02','water_flow-3',v=.8,lo=80,hi=1500,seg=5,swell=.3).some(12,2.2,'esc:water_drops','freesound/drip',wet=.9,v=(.85,1.25),one=True,room=2.2).done()
    T('Stream',10).bed(1.0,'water_flow-2','sfx100v2_loop_water_02',lo=150,seg=4).bed(.6,'loop_water_01',lo=300,seg=2.6).done()
    T('Falls',10).bed(1.0,'sfx100v2_loop_water_01','water_flow-3',v=.85,lo=60,seg=4).bed(.6,'esc:rain/',lo=800,seg=4).done()
    T('Lake',16).bed(1.0,'esc:sea_waves/4-182613-A','esc:sea_waves/2-133863',v=.75,lo=70,hi=1800,seg=5,xf=1.6,swell=.4).some(8,1.6,'esc:water_drops','freesound/drip',wet=.8,one=True,room=2.2).done()
    T('Clock',4).some(1,1.0,'opengameart/clock_tick-1',v=(.80,.801),wet=.12,one=True,at=[0,2]).some(1,1.0,'opengameart/clock_tick-1',v=(.70,.701),wet=.12,one=True,at=[1,3]).done(.045)
    T('Cauldron',8).bed(1.0,'water_boiling','loop_bubbles_02','loop_bubbles_1',v=.8,lo=60,seg=3).some(4,1.8,'bubbles-[1245]','burble',v=(.6,.8),most=1.2).done()
    T('Fountain',8).bed(1.0,'loop_water_01','water_flow-1','loop_water_03',lo=250,seg=3).some(5,.8,'splash_0[1-4]',v=(1.1,1.4),most=.6).done()
    T('FishTank',8).bed(1.0,'loop_bubbles_02','loop_bubbles_1',v=1.1,lo=150,seg=3).bed(.25,'Computer Fan',lo=60,hi=300,seg=3).done()
    T('Kettle',8).bed(.8,'water_boiling',lo=200,seg=2.5).bed(.5,'frying_sizzle-[24]',lo=1500,seg=3).some(9,.9,'Metal Lid','metalPot',v=(1.1,1.4),most=.25).done()
    T('Vinyl',12).bed(1.0,'Classic Record Fuzz','Good Clean Noise','Record Loop',lo=60,seg=5).done(.06)
    T('Bees',8).bed(1.0,'freesound/bee',lo=100,seg=2.6,xf=.6,swell=.3).done()
    T('Birds',16).some(6,1.0,'esc:chirping_birds','opengameart/bird-[1-5]',lo=700,most=3.0,wet=.1).done(.08)
    T('Cats',20).some(3,1.0,'opengameart/cat-[13]','Cat Meows - Food Time',v=(.9,1.1),most=1.4,wet=.1).bed(.12,'freesound/snore-1',v=1.7,lo=60,hi=700,seg=3).done(.06)
    T('Coil',8).bed(1.0,'NazdyNate - Computer Monitor','NazdyNate - EM Room',lo=80,seg=3).bed(.5,'forceField_00[0-2]',v=.8,lo=80,seg=2.5).some(6,2.2,'opengameart/electric','MMRetro.*Electric[12]\\.',v=(.9,1.3),most=.5).done()
    T('Orrery',8).some(16,1.0,'Ratchet Muted','Cable Coiler',v=(.8,1.0),one=True,wet=.15,at=[k*.5 for k in range(16)]).bed(.2,'Small Fan',v=.6,lo=60,hi=500,seg=3).done(.05)
    T('Penguins',18).some(5,1.0,'freesound/duck',v=(1.15,1.35),most=.9,wet=.2).bed(.12,'esc:wind/1-29532',lo=900,seg=4).done(.06)
    T('HotSpring',10).bed(1.0,'loop_bubbles_02','water_boiling',v=.85,lo=80,seg=3).bed(.6,'loop_water_02',lo=150,seg=4).done()
    T('Wheel',6).bed(1.0,'loop_machine_01','Small Fan',v=.7,lo=60,hi=1200,seg=2.5).some(6,.7,'mud_0[1-9]','squish',v=(.8,1),most=.4).done(.06)
    T('Pages',18).some(6,1.0,'page_turn','Page Turn','bookFlip',wet=.1,most=1.2).some(3,.5,'Pen Writing','Mech Pencil Writing',most=1.8).done(.035)
    T('Kitchen',12).bed(1.0,'frying_sizzle-[24]',lo=400,seg=4).some(2,1.6,'chop_food-[1-3]',most=1.6,wet=.1).some(3,1.0,'opengameart/dishes','metalPot',most=.8,wet=.1).done()
    T('Glasses',16).some(6,1.0,'glass_0[1-6]\\.','Glass Glasses','impactGlass_light','opengameart/pour',most=1.0,wet=.2).some(2,.8,'opengameart/drink',most=.7).done(.045)
    T('Smithy',12).bed(1.0,f+'5-189212','campfire-3',lo=100,seg=3).some(1,2.0,'opengameart/hammer-[45]',wet=.25,at=[2,2.5,3.0,3.2,8.0,8.5,9.0]).some(1,1.4,'frying_sizzle-2',at=[5.5],most=1.5).done()
    T('Coins',12).some(7,1.0,'chips-(handle|stack)','item_coins','handleCoins',most=.8,wet=.1).some(1,.8,'KerChing1',at=[6.0]).done(.05)
    T('Mill',12).some(6,1.0,'esc:door_wood_creaks',v=(.6,.75),most=1.6,wet=.15,at=[0,2.1,4.0,6.0,8.1,10.0]).bed(.35,'Outside.wav',lo=150,hi=1500,swell=.4).done(.06)
    T('Hooves',16).some(5,1.0,'impactWood_light','impactSoft_medium',v=(.7,.8),one=True,wet=.1).some(1,1.0,'opengameart/horse',v=(.9,.91),wet=.2,at=[9.0]).some(2,.6,'esc:breathing/5',v=(.6,.7),most=1.0).done(.05)
    T('Engine',8).bed(1.0,'generator-2','sfx100v2_loop_machine_01',v=.9,lo=45,seg=3).some(8,.9,'opengameart/hiss-[24]',v=(.8,.9),most=.35,at=[k*1.0 for k in range(8)]).done()
    T('GhostRiver',16).bed(1.0,'loop_water_02','water_flow-3',v=.55,lo=70,hi=1300,seg=6,swell=.45).bed(.45,'opengameart/wind-1','esc:wind/5-179496-B',v=.7,lo=150,hi=1500,xf=1.8,swell=.5).some(2,.6,'80-CC0-creature-SFX/howl',v=(.7,.8),wet=.9,hi=1500,most=4,room=2.4).done()
    T('Gold',14).bed(1.0,'water_boiling','loop_bubbles_02',v=.45,lo=45,hi=1100,seg=5,swell=.35).bed(.5,'Air Vent',v=.6,lo=40,hi=240).some(6,1.6,'bubbles-[1245]','burble',v=(.42,.6),most=1.8,wet=.35).some(4,.5,'item_coins','item_gem',v=(.8,1),wet=.6,most=.6).done()
    T('Arcade',14).some(9,1.0,'retro_beep','retro_coin','digital-audio/(phaseJump|powerUp|zapThreeToneUp|threeTone)','50-CC0-retro-synth-SFX/power_up',v=(.9,1.1),most=.9,wet=.1,hi=6000).done(.05)
    T('Belt',8).bed(1.0,'loop_machine_01','sfx100v2_loop_machine_04',v=.85,lo=60,hi=2400,seg=2.6).some(16,1.4,'Ratchet Harsh','impactPlate_light',v=(.7,.9),one=True,at=[k*.5 for k in range(16)],wet=.1).done()
    T('Fan',10).bed(1.0,'Large Fan','Outdoor AC',lo=50,hi=2500,seg=4).done()
    T('Telegraph',12).some(1,1.0,'metalClick','switch_0[1-3]','Model D - Switch',v=(1.0,1.2),one=True,at=[.5,.68,.95,1.13,1.31,1.7,2.0,2.18,2.6,2.78,2.96,3.3,5.8,6.1,6.28,6.46,6.9,7.08,7.5,7.8,7.98,8.3]).bed(.1,'Computer Fan',lo=60,hi=400,seg=3).done(.045)
    T('Buoy',12).some(1,1.3,'100-CC0-SFX/bell_0[13]','bell-3',v=(.62,.66),wet=.4,at=[.6,2.3,5.4,7.0,10.1],most=2.5).bed(.8,'esc:sea_waves/2-133863','loop_water_02',lo=150,hi=2500,seg=4,swell=.4).done()
    T('Choir',16).some(1,1.0,'freesound/wolf|80-CC0-creature-SFX/howl',v=(.7,.71),wet=.9,hi=1600,most=5,at=[0,5.4,10.8],room=2.4).some(1,.8,'freesound/wolf|80-CC0-creature-SFX/howl',v=(.94,.941),wet=.9,hi=1800,most=4,at=[2.6,8.1,13.3],room=2.4).done(.06)
    # the carousel's own waltz (made up here), on a music box
    B=60/152; bar=[(67,),(72,),(76,),(79,)]; mel=[(0,79,1),(2,76,1),(3,79,1),(5,81,1),(6,83,2),(9,79,2),(12,81,1),(14,78,1),(15,81,1),(17,83,1),(18,84,2),(21,81,2),(24,86,1),(26,84,1),(27,83,1),(29,81,1),(30,79,1),(32,76,1),(33,74,2),(36,76,1),(37,78,1),(38,79,1),(39,81,1),(41,78,1),(42,79,3)]; ch=[55,55,52,52,50,50,57,57,50,50,55,52,57,50,55,55]
    N=[(t*B,m,1.0) for t,m,_ in mel]+[(k*3*B,c+12,.55) for k,c in enumerate(ch)]+[((k*3+q)*B,c+12+(4 if c in (55,50) else 3),.32) for k,c in enumerate(ch) for q in (1,2)]+[((k*3+q)*B,c+19,.32) for k,c in enumerate(ch) for q in (1,2)]
    s=tune('Amb_Carousel',48*B,N,('MMRetro.*Bell[35]','100-CC0-SFX/bell_02'),wet=.18); s.__class__=Thing; s.done(.07)


def dream():
    # the dream's drone: a cello's lowest strings, slowed, under what was there before
    s=Loop('DreamDrone',20.0,9); o=E.read(os.path.join(OLD,'Intro','DreamDrone.wav')); o=np.resize(o,s.n); r0=rms(o)
    s.bed(1.0,'Cello.*C2 - Sustain','Cello.*G2 - Sustain',v=.5,lo=35,hi=900,seg=7,xf=2.4,swell=.25).bed(.35,'Air Vent',v=.55,lo=35,hi=260,xf=2.0,swell=.4).some(3,.5,'opengameart/chime-[24]','opengameart/magic-[13]',v=(.45,.6),wet=.9,hi=2600,most=5,room=2.6)
    x=s.x/rms(s.x)*.8+o/rms(o)*.75; x=x/rms(x)*r0; save('Intro','DreamDrone',np.clip(x,-.98,.98)); MADE['Intro/DreamDrone']=dict(recipe='loop, over the old one',layers=[('loop','',{},s.log)])
    # whispers: breaths, near and far, left and right, round what was there before
    w=wave.open(os.path.join(OLD,'Intro','Whispers.wav')); q=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype(float)/32768
    q=np.stack([resample_poly(q[:,c],1,2) for c in (0,1)],1); out=[]; log=[]
    for c in (0,1):
        s=Loop('Whispers',16.0,21+c).some(7,1.0,'opengameart/breath','esc:breathing','80-CC0-creature-sfx-2/breath','80-CC0-creature-SFX/breath',v=(.8,1.25),lo=500,wet=.5,most=2.0,room=1.8).some(3,.5,'opengameart/leaves','esc:wind/1-29532',v=(.6,.8),lo=700,wet=.5,most=2.0)
        y=q[:,c]; n=min(len(y),s.n); y=y[:n]; z=s.x[:n]; z=z/rms(z)*rms(y)*.7+y*.75; out.append(z/rms(z)*rms(y)); log+=s.log
    z=np.clip(np.stack(out,1),-.98,.98)
    with wave.open(os.path.join(AUDIO,'Intro','Whispers.wav'),'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((z*32767).astype('<i2').tobytes())
    MADE['Intro/Whispers']=dict(recipe='breaths over the old one',layers=[('loop','',{},log)])
    # the Tech school's casting sound
    tmp=tempfile.mkdtemp(); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',os.path.join(OLD,'Cast','FX_CastingSound_Tech.mp3'),'-ac','1','-ar',str(SR),tmp+'/tech.wav'],check=True)
    x=E.read(tmp+'/tech.wav'); y,parts=E.make('Tech_Cast','orig+~electric!.45+*ratchet!.5+power!.5',x); E.write(tmp+'/tech2.wav',y); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',tmp+'/tech2.wav','-ar','44100','-b:a','160k',os.path.join(AUDIO,'Cast','FX_CastingSound_Tech.mp3')],check=True)
    MADE['Cast/FX_CastingSound_Tech']=log_of('orig+~electric!.45+*ratchet!.5+power!.5',parts)
