import sys,os,talk
os.makedirs(talk.R+'scenes',exist_ok=True)
for w in sys.argv[1:]: print(w,talk.scene(w,talk.R+f'scenes/{w}.mp4'),flush=True)
