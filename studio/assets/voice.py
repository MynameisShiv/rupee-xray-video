# usage: python3 voice.py scenes.json VOICE_ID   (JSON list: one Devanagari/English narration string per scene)
# The key is added by the environment's network secret; a placeholder header is enough. Never print or ask for a key.
import sys,json,base64,subprocess,wave
H='https://api.sarvam.ai'
def call(*a):
    r=subprocess.run(['curl','-sS','-m','120','--fail-with-body',*a],capture_output=True,text=True)
    if r.returncode: sys.exit('Sarvam failed: '+(r.stderr+r.stdout)[:400])
    return json.loads(r.stdout)
if len(sys.argv)<3: sys.exit('usage: python3 voice.py scenes.json VOICE_ID  (the voice ID is given in the task prompt, never stored here)')
vid=sys.argv[2]
dur=[];pcm=b'';SR=48000
for i,t in enumerate(json.load(open(sys.argv[1]))):
    d=call('-X','POST',H+'/voices/clone','--form-string','voice_id='+vid,'--form-string','text='+t,'--form-string','language_code=hi-IN','--form-string','output_audio_codec=wav','--form-string',f'speech_sample_rate={SR}')
    open(f's{i}.wav','wb').write(base64.b64decode(d.get('audio_b64') or d['audio']))
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f's{i}.wav','-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True,check=True).stdout
    n=len(raw)//2; n2=-(-(n+int(.35*SR))//1600)*1600   # 0.35 s breath, whole 30 fps frames
    pcm+=raw+b'\0\0'*(n2-n); dur.append(n2/SR)
w=wave.open('voice.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes(pcm);w.close()
json.dump(dur,open('durations.json','w'));print('scene seconds',dur,'total',sum(dur))
