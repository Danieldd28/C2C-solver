with open('whatisthis.dec', 'r') as f:
    content = f.read()

result = bytearray()
for line in content.strip().split('\n'):
    parts = line.split()
    for word in parts[1:]:  # Skip the offset field
        val = int(word, 8)
        result.append(val & 0xFF)          # Low byte (little-endian)
        result.append((val >> 8) & 0xFF)   # High byte
text = result.decode('ascii')
