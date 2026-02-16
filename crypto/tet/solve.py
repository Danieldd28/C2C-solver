#!/usr/bin/env python3
from gmpy2 import mpz, iroot, gcd, invert, isqrt
import socket, sys
from itertools import combinations

class S:
    def __init__(s):
        s.sk = socket.create_connection(("challenges.1pc.tf", 33169))
        s.sk.settimeout(120)
        s.buf = b""
        
    def getl(s):
        while b"\n" not in s.buf:
            s.buf += s.sk.recv(4096)
        i = s.buf.index(b"\n")
        line, s.buf = s.buf[:i], s.buf[i+1:]
        return line.decode()
    
    def getv(s, prefix):
        while True:
            l = s.getl()
            if l.startswith(prefix):
                return mpz(l.split("=", 1)[1].strip(), 16)
    
    def wait(s, marker):
        m = marker.encode() if isinstance(marker, str) else marker
        while m not in s.buf:
            s.buf += s.sk.recv(4096)
        i = s.buf.index(m) + len(m)
        o, s.buf = s.buf[:i], s.buf[i:]
        return o
    
    def rr(s, x, n, B):
        x %= n
        r0, r1, t0, t1 = n, x, 0, 1
        while r1 > B:
            q = r0 // r1
            r0, r1 = r1, r0 - q*r1
            t0, t1 = t1, t0 - q*t1
        return (int(r1), int(t1)) if (int(r1) - int(x)*int(t1)) % int(n) == 0 else (int(-r1), int(-t1))
    
    def agcd(s, F):
        # LLL
        try:
            from fpylll import IntegerMatrix, LLL
            n, X = len(F), 1 << 6001
            M = [[0]*n for _ in range(n)]
            M[0][0] = X
            for i in range(1, n): M[0][i] = int(F[i])
            for i in range(1, n): M[i][i] = -int(F[0])
            A = IntegerMatrix.from_matrix(M)
            LLL.reduction(A)
            for i in range(min(20, n)):
                q = abs(int(A[i,0]) // X)
                if q < 2: continue
                M1 = (int(F[0]) - (int(F[0]) % q)) // q
                if M1 > (1<<6500) and all((int(f) % M1) < (1<<6000) for f in F):
                    return M1
        except: pass
        
        # Pairwise GCD
        g = None
        for i, j in combinations(range(len(F)), 2):
            diff = abs(int(F[i]) - int(F[j]))
            g = diff if g is None else gcd(g, diff)
        
        if g and g > (1<<6500):
            for p in [2,3,5,7,11,13,17,19,23,29,31]:
                while g % p == 0: g //= p
            return g
        return None
    
    def crk(s, N, a, b, f, z, U2, M1):
        e = int(f // M1)
        if e < 2: return 0
        
        N3 = N ** 3
        ab = a * b
        
        # Fast path: estimate k from e/N^3 ≈ d/k
        # k/d ≈ N^3/e, and d ≈ 2^1024, so k ≈ N^3 * 2^1024 / e
        est_k = int((N3 << 1024) // e)
        
        # Search around estimate
        for delta in range(-1000, 1000):
            k = est_k + delta
            if k <= 0: continue
            
            ed1 = e * k  # using k as d temporarily to check
            # Actually ed - 1 = k*phi, so d is what we want
            # We have e, we want d such that ed ≡ 1 (mod phi)
            # So ed - 1 = k*phi for some k
            # We iterate k, compute phi = (ed-1)/k, check if valid
            
            # But we don't know d yet... use convergents but bounded
            pass
        
        # Optimized convergents - stop early if d too big
        x, y = e, N3
        p0, p1, q0, q1 = 0, 1, 1, 0
        
        while y:
            q = x // y
            x, y = y, x - q*y
            p0, p1 = p1, q*p1 + p0
            q0, q1 = q1, q*q1 + q0
            
            d = int(q1)
            if d == 0: continue
            if d > (1 << 1100): break  # Too big
            
            k = int(p1)
            if k == 0: continue
            
            ed1 = e * d - 1
            if ed1 % k: continue
            
            phi = ed1 // k
            if not (0 < phi < N3): continue
            
            # Recover p,q
            S = N3 + ab - phi
            P = ab * N3
            D = S*S - 4*P
            if D < 0: continue
            
            rD = isqrt(D)
            if rD*rD != D: continue
            if (S + rD) % 2: continue
            
            X, Y = (S + rD)//2, (S - rD)//2
            if X*Y != P: continue
            
            # Check factorizations
            for Xp, Yp, ap, bp in [(X,Y,b,a), (Y,X,b,a)]:
                if Xp % ap or Yp % bp: continue
                p = iroot(Xp//ap, 3)[0]
                q = iroot(Yp//bp, 3)[0]
                if p*q != N: continue
                
                # Verify
                lam = (p-1)*(q-1)//gcd(p-1,q-1)
                w = int(U2 % N)
                try:
                    ss = int(pow(w, invert(d, lam), N))
                    if pow(ss, d, N) == w and pow(w, e, N) == int(z):
                        return ss
                except: pass
        return 0
    
    def go(s):
        R = []
        for i in range(12):
            s.wait(f"=== Round {i+1}/12 ===")
            N = s.getv("N =")
            ab = s.getv("a/b =")
            f = s.getv("f =")
            z = s.getv("z =")
            s.getv("g =")
            U2 = s.getv("U2 =")
            a, b = s.rr(ab, N, 1<<1000)
            R.append((N, a, b, f, z, U2))
            print(f"R{i+1} ok")
        
        M1 = s.agcd([r[3] for r in R])
        print(f"M1: {M1.bit_length() if M1 else 0}b")
        if not M1: return
        
        for i, (N, a, b, f, z, U2) in enumerate(R):
            print(f"Cracking R{i+1}...", end="", flush=True)
            ans = str(s.crk(N, a, b, f, z, U2, M1))
            print(f" {ans[:30]}...")
            s.wait(b">> ")
            s.sk.send((ans + "\n").encode())
        
        while True:
            try: 
                d = s.sk.recv(4096)
                if not d: break
                print(d.decode(), end="")
            except: break

if __name__ == "__main__":
    S().go()
