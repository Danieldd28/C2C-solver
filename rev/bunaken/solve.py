import base64, hashlib
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import zstandard as zstd

def solve():
    with open('flag.txt.bunakencrypted','rb') as f:
        blob = base64.b64decode(f.read())

    iv = blob[:16]
    ct = blob[16:]
    key = hashlib.sha256(b'sulawesi').digest()[:16]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    pt = cipher.decrypt(ct)
    pad = pt[-1]
    pt = pt[:-pad]
    flag = zstd.ZstdDecompressor().decompress(pt)
    print(flag.decode())

if __name__ == "__main__":
    solve()
