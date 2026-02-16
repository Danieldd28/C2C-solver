import sys
import urllib.parse
import re


with open('/tmp/chall1/gk/dist_data/access.log', 'r') as f:
   lines = f.readlines()


email_chars = {}
for line in lines:
   if 'sqlmap' not in line:
       continue
   decoded = urllib.parse.unquote(line)
   if 'user_email' not in decoded:
       continue
  
   m = re.search(r'user_email.*?,(\d+),1\)\)([>!]=?)(\d+)', decoded)
   if m:
       pos = int(m.group(1))
       op = m.group(2)
       val = int(m.group(3))
      
       if op == '!=':
           email_chars[pos] = chr(val)


if email_chars:
   max_pos = max(email_chars.keys())
   email = ''
   for i in range(1, max_pos + 1):
       if i in email_chars:
           email += email_chars[i]
       else:
           email += '?'
   print(f'Extracted email: {email}')
   print(f'Characters found: {len(email_chars)}')
   for pos in sorted(email_chars.keys()):
       print(f'  pos {pos}: {email_chars[pos]} (ord={ord(email_chars[pos])})')
else:
   print('No email characters found')


for field in ['user_pass', 'user_login']:
   chars = {}
   for line in lines:
       if 'sqlmap' not in line:
           continue
       decoded = urllib.parse.unquote(line)
       if field not in decoded:
           continue
       m = re.search(field + r'.*?,(\d+),1\)\)([>!]=?)(\d+)', decoded)
       if m:
           pos = int(m.group(1))
           op = m.group(2)
           val = int(m.group(3))
           if op == '!=':
               chars[pos] = chr(val)
  
   if chars:
       max_pos = max(chars.keys())
       result = ''
       for i in range(1, max_pos + 1):
           result += chars.get(i, '?')
       print(f'\nExtracted {field}: {result}')
