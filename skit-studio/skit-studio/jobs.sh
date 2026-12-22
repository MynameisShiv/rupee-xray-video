S=/tmp/claude-0/s/057370319040/scratchpad
cat > /tmp/claude-0/s/057370319040/scratchpad/_j.py <<'P'
import sys; sys.path.insert(0,'/home/claude/rupee-xray-cast/studio')
from people import *
S='/tmp/claude-0/s/057370319040/scratchpad/'
J=[(n,'warm','X',0,800,1000,28) for n in CAST]+[(w,m,v,0,560,700,20) for w,m,v in (('pinky','happy','B'),('pinky','sad','X'),('pinky','angry','X'),('pinky','shock','C'),('papa','happy','B'),('papa','sad','X'),('boss','smug','X'),('boss','shock','C'))]+[('pinky','worry',v,0,720,1280,16) for v in 'XABCDEF']+[('pinky','worry','X',1,720,1280,16)]
k=int(sys.argv[1])
for i,(n,m,v,b,w,h,q) in enumerate(J):
    if i%2==k: portrait(n,S+f'z_{n}_{m}_{v}{b}_{w}.png',m,v,b,w,h,q)
P
python3 $S/_j.py 0 & python3 $S/_j.py 1 & wait
