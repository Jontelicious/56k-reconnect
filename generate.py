#!/usr/bin/env python3
"""Generate original dial-up-inspired ringtones; no recorded samples required."""
from pathlib import Path
import argparse
import shutil
import subprocess
import tempfile
import wave
import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
DIGITS = {'1':(697,1209),'2':(697,1336),'3':(697,1477),
          '4':(770,1209),'5':(770,1336),'6':(770,1477),
          '7':(852,1209),'8':(852,1336),'9':(852,1477),'0':(941,1336)}


def time(sec):
    return np.arange(round(sec * SR)) / SR


def edge(x, ms=8):
    x = x.copy()
    n = min(len(x)//2, round(SR*ms/1000))
    if n:
        ramp = np.sin(np.linspace(0, np.pi/2, n))**2
        x[:n] *= ramp
        x[-n:] *= ramp[::-1]
    return x


def silence(sec):
    return np.zeros(round(sec*SR))


def tone(freqs, sec, level=.5):
    t = time(sec)
    return edge(level * sum(np.sin(2*np.pi*f*t) for f in freqs)/len(freqs))


def sweep(start, stop, sec, level=.5):
    t = time(sec)
    return edge(level*np.sin(2*np.pi*(start*t+(stop-start)*t*t/(2*sec))))


def noise(sec, rng, low=350, high=3400, level=.35):
    x = sosfilt(butter(3, [low, high], btype='bandpass', fs=SR, output='sos'),
                rng.standard_normal(len(time(sec))))
    return edge(level*np.tanh(x*2.7))


def fsk(sec, rng, f0=1200, f1=2400, baud=300, level=.42):
    n = len(time(sec))
    indices = np.floor(np.arange(n)*baud/SR).astype(int)
    symbols = rng.integers(0, 2, size=indices[-1]+1)
    freq = np.where(symbols[indices], f1, f0)
    return edge(level*np.sin(2*np.pi*np.cumsum(freq)/SR))


def scramble(sec, rng, level=.55):
    t = time(sec)
    # Modulated carriers plus telephone-band noise, not an actual V.90 signal.
    a = fsk(sec, rng, 900, 2350, 600, .27)
    b = fsk(sec, rng, 1350, 3100, 1200, .20)
    c = noise(sec, rng, 600, 3400, .23)
    return edge(level/.55*(a+b+c)*(0.78+0.22*np.sin(2*np.pi*7*t)**2))


def dialing():
    parts = [tone([350,440], .85, .42), silence(.16)]
    for digit in '5550100':
        parts += [tone(DIGITS[digit], .115, .65), silence(.075)]
    return np.concatenate(parts)


def ringback():
    return np.concatenate([tone([440,480],1.5,.4),silence(1.0),tone([440,480],.75,.4),silence(.12)])


def answer(sec=2.3):
    t = time(sec)
    reversals = np.where((np.floor(t/.45).astype(int)%2)==0,1,-1)
    return edge(.56*(1+.16*np.sin(2*np.pi*15*t))*np.sin(2*np.pi*2100*t)*reversals)


def handshake(rng):
    return np.concatenate([
        fsk(1.0,rng,980,1180,300),silence(.12),
        fsk(1.2,rng,1650,1850,300),
        sweep(600,2800,.6),sweep(2800,1100,.55),
        tone([1200,2400],.45),
        scramble(2.4,rng),silence(.08),
        fsk(1.3,rng,1200,2400,1200),scramble(3.0,rng),
        sweep(2400,1500,.4,.35),scramble(1.4,rng,.43)])


def finish(rng):
    return np.concatenate([scramble(2.4,rng,.48),tone([1800],.22,.28),noise(.35,rng,level=.18),silence(.35)])


def build(name):
    rng=np.random.default_rng({'classic':56,'instant':90,'sms':92,'failed':404,'hacker':1337}[name])
    if name=='classic':
        parts=[dialing(),ringback(),answer(),silence(.12),handshake(rng),finish(rng)]
    elif name=='instant':
        parts=[answer(.7),handshake(rng),scramble(.75,rng),silence(.22)]
    elif name=='sms':
        parts=[tone([2100],.25),fsk(.48,rng,980,1850,300),sweep(900,2600,.25),scramble(1.15,rng),tone([1800],.12,.25),silence(.18)]
    elif name=='failed':
        busy=np.concatenate([tone([480,620],.5,.48),silence(.5)])
        parts=[dialing(),ringback(),answer(1.5),fsk(1.2,rng),scramble(3.2,rng),silence(.25),scramble(1.7,rng),sweep(2400,400,.6),silence(.25),busy,busy,busy,silence(.2)]
    else:
        # Original retro-terminal chirps, not sampled from a film or game.
        boot=np.concatenate([tone([f],.12,.30) for f in [420,840,630,1260,1680]])
        keys=np.concatenate([noise(.035,rng,level=.35) if i%2==0 else silence(.045) for i in range(24)])
        parts=[boot,keys,dialing(),ringback(),answer(),handshake(rng),scramble(2.3,rng),sweep(300,2100,.65),boot,finish(rng)]
    x=np.concatenate(parts)
    # Emulate telephone bandwidth, limit peak and soften start/end.
    x=sosfilt(butter(3,[280,3600],btype='bandpass',fs=SR,output='sos'),x)
    x=edge(x,25)
    x *= (10**(-3/20))/max(np.max(np.abs(x)),1e-12)
    return x


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path(__file__).resolve().parent/'ringtones')
    args=parser.parse_args()
    if not shutil.which('ffmpeg'):
        parser.error('ffmpeg must be installed and on PATH')
    for folder in ('android','iphone'):
        (args.output/folder).mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        wav=Path(tmp)/'audio.wav'
        for name in ('classic','instant','sms','failed','hacker'):
            x=build(name)
            with wave.open(str(wav),'wb') as out:
                out.setparams((1,2,SR,0,'NONE','not compressed'))
                out.writeframes(np.rint(x*32767).astype('<i2').tobytes())
            for folder,ext,codec in [('android','mp3','libmp3lame'),('iphone','m4r','aac')]:
                dest=args.output/folder/f'56k-{name}.{ext}'
                cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(wav),'-c:a',codec,'-b:a','128k','-map_metadata','-1','-metadata',f'title=56K Reconnect - {name.title()}']
                if ext=='m4r':
                    cmd+=['-f','ipod','-movflags','+faststart']
                subprocess.run(cmd+[str(dest)],check=True)
            print(f'{name}: {len(x)/SR:.2f} seconds')


if __name__=='__main__':
    main()
