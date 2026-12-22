import asyncio, edge_tts, os, ssl, aiohttp, subprocess, json, parselmouth
from parselmouth.praat import call
M,S='hi-IN-MadhurNeural','hi-IN-SwaraNeural'
# who, voice, rate, formant ratio (voice "body size"; pitch untouched), text
L=[('papa',M,'-2%',.96,'यार, EMI सिर्फ़ पाँच दिन late हुई, और मेरा phone lock कर दिया!'),
('pinky',S,'+0%',1.04,'पापा, exam form का OTP उसी phone पे आएगा... और आज last date है!'),
('boss',M,'-2%',.90,'पहले पैसे दो, फिर phone खुलेगा। Form तुम्हारी problem है।'),
('pinky',S,'-6%',1.04,'रहने दो पापा... मैं अगले साल भर दूँगी।'),
('ullu',M,'+5%',1.09,'अगले साल नहीं, आज ही भरेगी!'),
('ullu',M,'+5%',1.09,'Boss, ये phone lock करके तुम ख़ुद फँस गए।'),
('ullu',M,'+5%',1.09,'एक January से RBI का rule है। तीस दिन से पहले phone पर रोक नहीं, और SMS कभी बंद नहीं।'),
('pinky',S,'+4%',1.04,'और जो दस घंटे पापा का phone बंद रहा, उसका क्या?'),
('ullu',M,'+5%',1.09,'ग़लत lock के हर घंटे के ढाई सौ रुपये। दस घंटे के ढाई हज़ार, Boss देगा!'),
('papa',M,'-8%',.96,'Form भर दे बेटा... तेरा साल बच गया।'),
('ullu',M,'+3%',1.09,'ये Reel उस दोस्त को भेजो, जिसके घर में phone EMI पर है।')]
async def m():
    for i,(w,v,r,f,t) in enumerate(L):
        if os.path.exists(f'{i}.mp3') and os.path.getsize(f'{i}.mp3')>5000: continue
        for k in range(6):
            try:
                await edge_tts.Communicate(t,v,rate=r,connector=aiohttp.TCPConnector(ssl=ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')),proxy=os.environ.get('HTTPS_PROXY')).save(f'{i}.mp3'); break
            except Exception as e: await asyncio.sleep(6)
        await asyncio.sleep(1.5)
asyncio.run(m()); tot=0
for i,(w,v,r,f,t) in enumerate(L):
    subprocess.run(f"ffmpeg -loglevel error -y -i {i}.mp3 -ac 1 -ar 48000 r{i}.wav",shell=True,check=True)
    s=parselmouth.Sound(f'r{i}.wav'); s=call(s,'Change gender',75,500,f,0,1,1); s.save(f'g{i}.wav','WAV')
    subprocess.run(f"ffmpeg -loglevel error -y -i g{i}.wav -af silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,highpass=f=70,loudnorm=I=-16:TP=-2 -ar 48000 -ac 1 {i}.wav",shell=True,check=True)
    d=float(subprocess.check_output(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {i}.wav",shell=True)); tot+=d; print(i,w,round(d,2))
    subprocess.run(f"../tools/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb -q -r phonetic -f json --extendedShapes GHX -o {i}.json {i}.wav",shell=True,check=True)
print('total speech',round(tot,1))
