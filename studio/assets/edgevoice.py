# usage: python3 edgevoice.py normal|deep   (run in the work folder; needs: pip install --break-system-packages edge-tts numpy)
# Free Microsoft Madhur voice (hi-IN-MadhurNeural, 3% slower). Reads scenes.json, writes voice.wav + durations.json.
# Optional cap.txt adds cap.js (word-timed captions, const K): one line per scene, Roman words, '|' between caption lines,
# word~n when one caption word covers n spoken words, e.g. 1,700~2 crore.
import sys,json,asyncio,subprocess,wave,os
import certifi
if os.path.exists('/root/.ccr/ca-bundle.crt'): certifi.where=lambda:'/root/.ccr/ca-bundle.crt'
import edge_tts
pitch={'normal':'+0Hz','deep':'-6Hz'}[sys.argv[1]]; SR=48000; G=.27
async def one(i,t):
    c=edge_tts.Communicate(t,'hi-IN-MadhurNeural',rate='-3%',pitch=pitch,boundary='WordBoundary'); w=[]
    with open(f's{i}.mp3','wb') as f:
        async for x in c.stream():
            if x['type']=='audio': f.write(x['data'])
            elif x['type']=='WordBoundary': w.append([x['offset']/1e7,x['duration']/1e7,x['text']])
    return w
async def main():
    dur=[];pcm=b'';K=[];caps=[l.strip() for l in open('cap.txt') if l.strip()] if os.path.exists('cap.txt') else None
    import numpy as np
    for i,t in enumerate(json.load(open('scenes.json'))):
        w=await one(i,t)
        a=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f's{i}.mp3','-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True,check=True).stdout,dtype='<i2')
        # real silences from the waveform, shortened to G seconds
        h=480; e=np.array([np.abs(a[k:k+h].astype(float)).max() for k in range(0,len(a),h)])>250
        out=[];cuts=[];k=0;pos=0
        while k<len(e):
            j=k
            while j<len(e) and e[j]==e[k]: j+=1
            seg=a[k*h:j*h]
            if not e[k]:
                g=.06 if k==0 else (.3 if j>=len(e) else G); m=int(g*SR)
                if len(seg)>m: cuts.append((k*h/SR+g/2,(len(seg)-m)/SR)); seg=np.concatenate([seg[:m//2],seg[-(m-m//2):]])
            out.append(seg);k=j
        a=np.concatenate(out); mp=lambda x:max(0,x-sum(min(c,max(0,x-p)) for p,c in cuts))
        ts=[mp(x[0]) for x in w]
        n2=-(-len(a)//1600)*1600; pcm+=a.tobytes()+b'\0\0'*(n2-len(a)); D=n2/SR; dur.append(D)
        if not caps: continue
        p=0;L=[]
        for line in caps[i].split('|'):
            ws=[];tt=[]
            for q in line.split():
                q,_,n=q.partition('~'); ws.append(q); tt.append(round(ts[p],3)); p+=int(n or 1)
            L.append([ws,tt])
        assert p==len(w),(i,p,len(w),[x[2] for x in w])
        K.append(L)
    w=wave.open('voice.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes(pcm);w.close()
    json.dump(dur,open('durations.json','w'));caps and open('cap.js','w').write('const K='+json.dumps(K,ensure_ascii=False)+';')
    print([round(x,1) for x in dur],round(sum(dur),1))
    for L in K: print(' / '.join(f'{l[1][0]:.1f} '+' '.join(l[0]) for l in L))
asyncio.run(main())
