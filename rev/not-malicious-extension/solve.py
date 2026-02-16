import sys
import re
import ast
import binascii

class CryptoUtils:
    CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'[::-1]
    
    @staticmethod
    def custom_b64decode(data: bytes) -> bytes:
        if isinstance(data, bytes):
            data = data.decode('ascii', errors='ignore')
        override = data.count('=')
        data = data.replace('=', 'A')
        binstring = ''.join(f'{CryptoUtils.CHARS.index(char):06b}' for char in data if char in CryptoUtils.CHARS)
        out = bytearray()
        for i in range(0, len(binstring), 8):
            chunk = binstring[i:i+8]
            if len(chunk) < 8: break
            out.append(int(chunk, 2))
        return bytes(out[:-override]) if override else bytes(out)

    @staticmethod
    def get_primes_from_extension():
        try:
            import c2cext
            candidates = []
            for name in dir(c2cext):
                if name.startswith('x') and callable(getattr(c2cext, name)):
                    try:
                        val = getattr(c2cext, name)()
                        if isinstance(val, int) and val.bit_length() > 500:
                            candidates.append(val)
                    except: pass
            return candidates[:2] # Return x2, x3
        except ImportError:
            print("[-] Critical: c2cext module not found. Run in the challenge environment.")
            sys.exit(1)

def iterative_key_solve(pt: bytes, ct_blocks: list[bytes], sbox: list[int]) -> bytes:
    hex_chars = b'0123456789abcdef'
    
    def check_transform(inp, out, k0, k1, k2, k3):
        # Re-implementation of the 'f2' inner logic
        x = inp
        xz0, xz1 = (k0//3)&0xFF, (k1%251)&0xFF
        xz2, xz3 = pow(k2, 3, 256), (-k3)&0xFF
        x = (x^k0)&0xFF; x=(x+k1)&0xFF; x=(x*(k2|1))&0xFF
        x = ((x|((~k3)&0xFF)) + x + 2 + ((~(x&k3))&0xFF))&0xFF
        x = (x+xz0)&0xFF; x=(x^xz1)&0xFF; x=(x+xz2)&0xFF; x=(x^xz3)&0xFF
        x = ((x&0xF0)|(k0&0x0F))&0xFF; x=(~x)&0xFF
        return sbox[x] == out

    samples_0 = [(pt[i], ct[i]) for ct in ct_blocks for i in range(0, 160, 8)]
    candidates = []
    for k0 in hex_chars:
        for k8 in hex_chars:
            for k1 in hex_chars:
                for k9 in hex_chars:
                    if all(check_transform(p, c, k0, k8, k1, k9) for p, c in samples_0):
                        candidates.append((k0, k8, k1, k9))
    
    samples_1 = [(pt[i], ct[i]) for ct in ct_blocks for i in range(1, 160, 8)]
    next_cands = []
    for s in candidates:
        k1, k9 = s[2], s[3]
        for k2 in hex_chars:
            for k10 in hex_chars:
                if all(check_transform(p, c, k1, k9, k2, k10) for p, c in samples_1):
                    next_cands.append(s + (k2, k10))
    candidates = next_cands

    samples_2 = [(pt[i], ct[i]) for ct in ct_blocks for i in range(2, 160, 8)]
    next_cands = []
    for s in candidates:
        k2, k10 = s[4], s[5]
        for k3 in hex_chars:
            for k11 in hex_chars:
                if all(check_transform(p, c, k2, k10, k3, k11) for p, c in samples_2):
                    next_cands.append(s + (k3, k11))
    candidates = next_cands

    samples_3 = [(pt[i], ct[i]) for ct in ct_blocks for i in range(3, 160, 8)]
    next_cands = []
    for s in candidates:
        k3, k11, k8 = s[6], s[7], s[1]
        for k4 in hex_chars:
            if all(check_transform(p, c, k3, k11, k4, k8) for p, c in samples_3):
                next_cands.append(s + (k4,))
    candidates = next_cands

    for pos in range(4, 7): # pos 4, 5, 6
        samples = [(pt[i], ct[i]) for ct in ct_blocks for i in range(pos, 160, 8)]
        next_cands = []
        for s in candidates:
            k_prev = s[-1]
            k_mid  = s[1 if pos==4 else (3 if pos==5 else 5)]
            k_last = s[3 if pos==4 else (5 if pos==5 else 7)]
            
            for k_next in hex_chars:
                if all(check_transform(p, c, k_prev, k_mid, k_next, k_last) for p, c in samples):
                    next_cands.append(s + (k_next,))
        candidates = next_cands

    if not candidates: return b""
    s = candidates[0]
    return bytes([s[0], s[2], s[4], s[6], s[8], s[9], s[10], s[11], s[1], s[3], s[5], s[7]])

def main():
    sys.path.append('.')
    import c2cext
    print("[*] Scanning chall.pyc for encrypted payloads...")
    with open('chall.pyc', 'rb') as f:
        candidates = re.findall(b'[A-Za-z0-9+/]{20000,}', f.read())
    
    pt_b64 = None
    check_ct = []
    decryptor = c2cext.x0O0O0O0000OOOOO0O000O000
    
    for c in candidates:
        decoded = CryptoUtils.custom_b64decode(c)
        if b'ZZZXXX' in decoded:
            parts = decoded.split(b'ZZZXXX')
            try:
                blob_str = parts[1].decode()
                blob = ast.literal_eval(blob_str)
                decrypted = decryptor(blob)
                suffix = parts[2].decode(errors='ignore')
                s = suffix.strip()
                if s.startswith(','): s = s[1:].strip()
                def extract_tuple(text):
                    depth = 0
                    start = -1
                    for i, char in enumerate(text):
                        if char == '(':
                            if depth == 0: start = i
                            depth += 1
                        elif char == ')':
                            depth -= 1
                            if depth == 0 and start != -1:
                                return text[start:i+1]
                    return None
                
                t_str = extract_tuple(s)
                if t_str:
                    try:
                        t = ast.literal_eval(t_str)
                        for item in t:
                            if isinstance(item, tuple) and len(item) == 44:
                                if all(isinstance(x, bytes) and len(x) == 160 for x in item):
                                    check_ct = item
                            if isinstance(item, str) and len(item) > 100 and item.startswith('x'):
                                if all(c in CryptoUtils.CHARS + 'x=' for c in item[:20]):
                                    pt_b64 = item
                    except: pass
                if not pt_b64:
                    m = re.search(r"'x([A-Za-z0-9+/]{100,})'", suffix)
                    if m: pt_b64 = "x" + m.group(1)
            
            except Exception as e:
                continue
            
            if pt_b64 and check_ct: break
    
    if not pt_b64:
        print("[-] Failed to extract constants.")
        return

    print(f"[+] Found payload. PT len: {len(pt_b64)}, Chunks: {len(check_ct)}")

    pt = CryptoUtils.custom_b64decode(pt_b64)
    if len(pt) % 8: pt = pt.ljust(len(pt) + 8 - (len(pt) % 8), b'\x00')
    
    sbox = [52, 6, 237, 216, 211, 21, 110, 163, 101, 149, 248, 194, 91, 244, 108, 238, 23, 27, 41, 13, 193, 190, 4, 138, 174, 252, 100, 38, 57, 142, 54, 67, 170, 251, 3, 31, 5, 168, 47, 148, 199, 224, 14, 191, 48, 187, 154, 220, 105, 253, 158, 60, 197, 207, 242, 71, 144, 206, 165, 215, 184, 81, 246, 186, 131, 75, 228, 92, 182, 125, 127, 114, 245, 87, 112, 17, 175, 59, 39, 94, 9, 73, 40, 83, 210, 169, 28, 46, 166, 85, 82, 147, 146, 26, 16, 106, 43, 221, 80, 232, 111, 223, 8, 160, 15, 128, 135, 179, 84, 203, 173, 29, 35, 109, 122, 172, 240, 86, 205, 70, 36, 219, 176, 196, 45, 241, 161, 247, 50, 204, 65, 195, 10, 230, 231, 189, 20, 78, 0, 208, 49, 171, 218, 66, 150, 117, 96, 34, 134, 192, 64, 140, 181, 93, 53, 107, 212, 118, 151, 51, 213, 226, 164, 143, 152, 177, 104, 56, 99, 235, 95, 234, 132, 19, 217, 25, 74, 236, 44, 7, 229, 103, 120, 183, 250, 76, 185, 102, 156, 61, 198, 22, 11, 2, 126, 42, 233, 157, 222, 18, 63, 159, 130, 123, 227, 68, 243, 24, 113, 129, 225, 153, 137, 167, 249, 89, 116, 62, 239, 188, 202, 115, 141, 30, 12, 200, 162, 32, 97, 79, 145, 178, 255, 1, 214, 139, 55, 180, 98, 69, 37, 201, 88, 209, 133, 72, 77, 119, 90, 254, 155, 124, 33, 58, 136, 121]
    xor_key = bytes.fromhex('37d5bc05382f92d0a098fc6fef0352474d291f2459688f63a630bf28d5a7a1507ed178e2f4baa8217f6e656c561e79b3f18d50a6da11cb57462df6d436f21113')

    full_hex = b""
    for i, ct in enumerate(check_ct):
        k = iterative_key_solve(pt, [ct], sbox)
        if not k:
            print(f"[-] Failed to solve chunk {i}")
            return
        full_hex += k
        sys.stdout.write(f"\r    Solved {i+1}/44")
        sys.stdout.flush()
    print("\n[+] All chunks solved.")

    print("[*] Generating RSA parameters from native extension...")
    x2, x3 = CryptoUtils.get_primes_from_extension()
    def next_prime(n):
        if n % 2 == 0: n += 1
        while True:
            if pow(2, n-1, n) == 1: return n
            n += 2

    p = next_prime(x2)
    q = next_prime(x3)
    n = p * q
    e = 65537
    d = pow(e, -1, (p-1)*(q-1))
    
    rsa_ct = binascii.unhexlify(full_hex)
    
    print("[*] Decrypting...")
    for pad in range(16):
        if pad > 0 and rsa_ct[-pad:] != b'X'*pad: continue
        ct_val = int.from_bytes(rsa_ct[:-pad] if pad else rsa_ct, 'big')
        m_val = pow(ct_val, d, n)
        msg = m_val.to_bytes((m_val.bit_length() + 7) // 8, 'big')
        flag = bytes(msg[i] ^ xor_key[i % len(xor_key)] for i in range(len(msg)))
        if b'C2C{' in flag:
            print(f"\n>>> FLAG: {flag.decode(errors='ignore')}\n")
            return

if __name__ == "__main__":
    main()
