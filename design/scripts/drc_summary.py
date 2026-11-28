import sys
cur=None; out={}
for l in open(sys.argv[1]):
    if '::' in l: cur=l.split('::')[1].strip(); continue
    if cur and l.strip(): out.setdefault(cur,[]).append([round(float(x)*0.005,3) for x in l.split()])
for k,v in out.items():
    print(f"{len(v):4d} {k}")
    seen=set()
    for b in v:
        key=(round(b[0]),round(b[1]))
        if key in seen: continue
        seen.add(key); print("       ",b)
