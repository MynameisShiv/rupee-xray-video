import subprocess, numpy as np, sound, talk
from talk import R
o='kitten papa tinda chacha ghost seth owl'.split(); T=[]
for w in o:
    d=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',f'{R}scenes/{w}.mp4']))/talk.F; T.append(sound.track(w,d))
sound.save(R+'mix.wav',np.concatenate(T)); open(R+'scenes/l.txt','w').write(''.join(f"file '{w}.mp4'\n" for w in o))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-i',R+'scenes/l.txt','-i',R+'mix.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-15:TP=-1.5','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',R+'out/Rupee_XRay_New_Cast_Talking.mp4'],check=True)
