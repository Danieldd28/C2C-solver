import sys, json, urllib.request, time
from z3 import *

M, J, R = 2147483647, 1000000, 10000000

def hit(url, body=None):
    r = urllib.request.Request(url,
        data=json.dumps(body).encode() if body else None,
        headers={'Content-Type':'application/json'} if body else {},
        method='POST' if body else 'GET')
    with urllib.request.urlopen(r) as x:
        return json.loads(x.read().decode())

def build(base):
    frames = hit(f"{base}/api/recent/30")
    frames.sort(key=lambda f: f['tickId'])
    chain = [frames[-1]]
    for f in reversed(frames[:-1]):
        if f['tickId'] + 1 == chain[-1]['tickId']:
            chain.append(f)
        else:
            break
    return chain[::-1]

def crack(frames):
    n = len(frames) * 25
    xs = [Int(f'z{i}') for i in range(n)]
    s = Solver()
    
    [s.add(x >= 0, x < M) for x in xs]
    [s.add(xs[i] == (xs[i-55] - xs[i-34]) % M) for i in range(55, n)]
    
    for t, f in enumerate(frames):
        o = t * 25
        for i in range(3):
            y = f['reels'][i]
            s.add(xs[o+i] * 10 >= y * M, xs[o+i] * 10 < (y+1) * M)
        y = int(f['jackpotPreview'])
        s.add(xs[o+3] * J >= y * M, xs[o+3] * J < (y+1) * M)
        for i, y in enumerate(map(int, f['sampleInts'])):
            x = xs[o+4+i]
            s.add(x == y) if y == M-1 else s.add(Or(x == y, x == y+1))
        for i, b in enumerate(bytes.fromhex(f['sampleBytesHex'])):
            s.add(xs[o+20+i] % 256 == b)
    
    s.check()
    m = s.model()
    xr = m[xs[-1]].as_long()
    return frames[-1]['tickId'], (xr * R) // M

def main():
    base = sys.argv[1].rstrip('/')
    while True:
        chain = build(base)
        print(f"[+] Chain length: {len(chain)}")
        
        for k in range(5, 18):
            try:
                tick, code = crack(chain[-k:])
                print(f"[+] Cracked k={k} -> code={code}")
                res = hit(f"{base}/api/redeem", {"tickId": tick, "code": code})
                print(res.get("flag"))
                return
            except:
                pass
        time.sleep(0.7)

if __name__ == "__main__":
    main()

