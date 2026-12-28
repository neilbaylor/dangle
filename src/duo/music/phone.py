# makes the arena tracks carry on a phone speaker (which plays almost nothing under 300 Hz): the deep bass is turned down, and its notes are
# given overtones higher up so the riff can still be heard; then the level is brought up. phone.py IN OUT.mp3
import sys,numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,sosfiltfilt,stft
def run(inp,out,target=-52.5,most=2.4):
    subprocess.run(['ffmpeg','-v','error','-y','-i',inp,'-ar','44100','-ac','2','/tmp/_p.wav'],check=True)
    sr,x=wavfile.read('/tmp/_p.wav');x=x.astype(np.float64)/32768
    f=lambda kind,fc,v:sosfiltfilt(butter(2,fc,kind,fs=sr,output='sos'),v,axis=0)
    bass=f('low',200,x);pk=np.abs(bass).max()+1e-9
    harm=f('high',240,np.tanh(8*bass/pk))*pk      # overtones of the bass line
    body=f('high',70,x)-0.8*f('low',160,x)        # deep bass down about 14 dB
    def lvl(y):
        y=y*0.89/np.abs(y).max();fq,t,Z=stft(y.mean(1),sr,nperseg=4096);P=(np.abs(Z)**2).mean(1);return 10*np.log10(P[fq>=300].sum()*2/4096+1e-12),y
    g=0
    for g in np.arange(0,most+.01,0.2):
        l,y=lvl(body+g*harm)
        if l>=target:break
    wavfile.write('/tmp/_q.wav',sr,(y*32767).astype(np.int16));subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/_q.wav','-c:a','libmp3lame','-b:a','96k','-joint_stereo','1',out],check=True)
    print('%-34s overtones %.1f  level above 300 Hz %.1f dB'%(out[-18:],g,l))
if __name__=='__main__':
    D='/home/claude/duo/music/modern/'
    run('mhome_loop.wav',D+'home1.mp3',-53.5,1.0);run('mgoal_sting.wav',D+'goal1.mp3',-53,1.0);run('mmiss_sting.wav',D+'miss1.mp3')
    for n in (2,3,4):
        run('/tmp/m2/modern_before/miss%d.mp3'%n,D+'miss%d.mp3'%n)
