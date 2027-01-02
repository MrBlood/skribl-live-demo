. harness/lab/asks/boot.sh
for i in $(seq 1 14); do OWNBYTES_PART=1 timeout 200 python harness/verify_ownbytes.py > /tmp/o$i.txt 2>&1; echo "go $i: exit $?"; grep -a "FAIL\]" /tmp/o$i.txt | cut -c1-700; done; true
