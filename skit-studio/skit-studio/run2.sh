python3 final.py kitten blink 2>&1 | grep -E "Error|error|rendered"
for c in papa tinda seth chacha ghost owl; do python3 final.py $c X A B C D E F blink 2>&1 | grep -E "Error|error|rendered" | grep -v CUEW; done
echo ALLDONE
