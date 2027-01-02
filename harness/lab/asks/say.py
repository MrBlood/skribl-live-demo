import base64, sys
d = base64.b64encode(open(sys.argv[1], "rb").read()).decode()
print("@@PIC", sys.argv[2], len(d))
for i in range(0, len(d), 4000): print("@@", sys.argv[2], d[i:i + 4000])
