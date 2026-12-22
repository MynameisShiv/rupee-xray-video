for c in papa sad happy duo pinky angry; do python3 final1.py $c hero 2>&1 | grep -E "Error|error|rendered" | grep -v CUEW; done
for c in papa pinky angry sad happy duo; do x=""; [ $c = sad -o $c = happy -o $c = duo ] && x="blink2"; [ $c = duo ] && x="blink2 smug"; python3 final1.py $c X A B C D E F blink $x 2>&1 | grep -E "Error|error|rendered" | grep -v CUEW; done
echo ALLDONE
