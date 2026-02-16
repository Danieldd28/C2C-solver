#!/usr/bin/env python3
import struct


fmt = 'QQHHi'
event_size = struct.calcsize(fmt)  # 24 bytes
EV_KEY = 1


# Linux key codes -> characters (standard US keyboard layout)
KEY_MAP = {
   2: '1', 3: '2', 4: '3', 5: '4', 6: '5', 7: '6', 8: '7', 9: '8', 10: '9', 11: '0',
   12: '-', 13: '=', 14: 'BACKSPACE', 16: 'q', 17: 'w', 18: 'e', 19: 'r', 20: 't',
   21: 'y', 22: 'u', 23: 'i', 24: 'o', 25: 'p', 26: '[', 27: ']', 28: 'ENTER',
   30: 'a', 31: 's', 32: 'd', 33: 'f', 34: 'g', 35: 'h', 36: 'j', 37: 'k', 38: 'l',
   39: ';', 40: "'", 41: '`', 43: '\\', 44: 'z', 45: 'x', 46: 'c', 47: 'v', 48: 'b',
   49: 'n', 50: 'm', 51: ',', 52: '.', 53: '/', 57: ' ',
   42: 'LSHIFT', 54: 'RSHIFT', 58: 'CAPSLOCK',
}


SHIFT_MAP = {
   '1': '!', '2': '@', '3': '#', '4': '$', '5': '%', '6': '^',
   '7': '&', '8': '*', '9': '(', '0': ')', '-': '_', '=': '+',
   '[': '{', ']': '}', '\\': '|', ';': ':', "'": '"', '`': '~',
   ',': '<', '.': '>', '/': '?',
}


with open('cron.aseng', 'rb') as f:
   data = f.read()


shift_held = False
caps_on = False
typed_chars = []


for i in range(0, len(data) - event_size + 1, event_size):
   tv_sec, tv_usec, ev_type, code, value = struct.unpack(fmt, data[i:i+event_size])


   if ev_type != EV_KEY:
       continue


   key_name = KEY_MAP.get(code, f'KEY_{code}')


   if value == 1:  # Key press
       if code in (42, 54):       # SHIFT down
           shift_held = True
           continue
       if code == 58:             # CAPSLOCK toggle
           caps_on = not caps_on
           continue


       if key_name == 'BACKSPACE':
           if typed_chars:
               typed_chars.pop()
       elif key_name == 'ENTER':
           typed_chars.append('\n')
       elif key_name == ' ':
           typed_chars.append(' ')
       elif len(key_name) == 1:
           # CAPSLOCK XOR SHIFT determines effective case for letters
           effective_shift = shift_held ^ caps_on
           if key_name.isalpha():
               typed_chars.append(key_name.upper() if effective_shift else key_name)
           else:
               typed_chars.append(SHIFT_MAP.get(key_name, key_name) if shift_held else key_name)


   elif value == 0:  # Key release
       if code in (42, 54):
           shift_held = False


print(''.join(typed_chars))
