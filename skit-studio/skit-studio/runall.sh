for c in papa tinda chacha ghost seth owl kitten; do python3 final.py $c hero 2>&1 | grep -E "Error|error|rendered" | grep -v CUEW; done
for c in papa tinda chacha ghost seth owl; do python3 final.py $c X A B C D E F G H blink 2>&1 | grep -E "Error|error|rendered" | grep -v CUEW; done
python3 final.py kitten blink 2>&1 | grep -E "Error|error|rendered"
