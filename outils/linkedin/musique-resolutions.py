# Musique originale douce (piano synthétique + nappe), 29 s, 44,1 kHz, générée par code.
import numpy as np, wave, sys
# Usage : python3 -I musique-resolutions.py sortie.wav [durée_s] [variante 0/1/2]
sr=44100; D=float(sys.argv[2]) if len(sys.argv)>2 else 29.0; V=int(sys.argv[3]) if len(sys.argv)>3 else 0; n=int(sr*D); t=np.arange(n)/sr
out=np.zeros(n)
T=[0,2,-3][V]
def hz(m): return 440*2**((m+T-69)/12)
def piano(m,start,dur,vel):
    i0=int(start*sr); L=int(min(dur+1.8,D-start)*sr)
    if L<=0: return
    tt=np.arange(L)/sr; f=hz(m)
    s=sum(a*np.sin(2*np.pi*f*k*tt)*np.exp(-tt*(1.6+k*0.9)) for k,a in [(1,1),(2,.45),(3,.18),(4,.08)])
    s*=np.minimum(1,tt/0.008)
    out[i0:i0+L]+=vel*s
bpm=[84,90,78][V]; b=60/bpm
# Progression : Fa maj7 - Ré m7 - Si♭ maj7 - Do sus4/Do  (2 mesures de 4 temps chacune = 8 temps)
prog=[([53,57,60,64],[65,69,72]),([50,53,57,60],[62,65,69]),([46,50,53,57],[62,65,70]),([48,53,55,60],[64,67,72])]
mel=[[72,69,67,69, 65,67,69,72, 70,69,65,62, 64,67,72,74],[69,72,74,72, 69,65,67,69, 70,72,74,77, 76,74,72,67],[65,67,69,72, 74,72,69,67, 65,69,70,74, 72,67,69,72]][V]
if V==1: prog=[prog[1],prog[2],prog[0],prog[3]]
if V==2: prog=[prog[2],prog[0],prog[3],prog[1]]
pos=0.0; k=0
while pos<D-2:
    basse,arp=prog[k%4]
    piano(basse[0]-12,pos,4*b,.30); piano(basse[0],pos,4*b,.16)
    for j in range(8):
        piano(arp[j%3] if j%2==0 else basse[1+(j//2)%3]+12, pos+j*b/2, b, .10)
    if k>=1:
        for j in range(4):
            if pos+j*b < D-2.5: piano(mel[(k*4+j)%16]+12, pos+j*b, b*.9, .13)
    # nappe
    i0=int(pos*sr); L=min(int(4*b*sr),n-i0); tt=np.arange(L)/sr
    for m in basse[1:]:
        out[i0:i0+L]+=.035*np.sin(2*np.pi*hz(m)*tt)*np.sin(np.pi*tt/(4*b))
    pos+=4*b; k+=1
# réverbe simple
for d,g in [(0.031,.3),(0.067,.22),(0.113,.16),(0.17,.1)]:
    s=int(d*sr); out[s:]+=g*out[:-s].copy()
env=np.minimum(1,t/1.2)*np.minimum(1,(D-t)/2.5)
out*=env; out/=np.abs(out).max(); out*=0.5
st=np.stack([out,np.roll(out,int(.012*sr))],1)
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((st*32767).astype(np.int16).tobytes()); w.close()
