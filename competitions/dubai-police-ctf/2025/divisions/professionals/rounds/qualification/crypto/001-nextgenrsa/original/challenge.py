# Native imports
import os

# Non-native imports
from Crypto.Util.number import *     # pip install pycryptodome

# Flag import
FLAG = os.environ.get('FLAG', 'flag{506f6c796d65726f5761734865726521}')
if isinstance(FLAG, str):
    FLAG = FLAG.encode()

nbits = 1024
p, q = [getPrime(nbits) for _  in "01"]
N = p * q
phi = (p - 1) * (q - 1)

while True:
    er = getRandomInteger(nbits // 4)
    r = getRandomInteger(nbits // 4)
    if GCD(er, phi) == 1 :
        dr = inverse(er, phi)
        d = dr + r
        if GCD(d, phi) == 1:
            e = inverse(d, phi)
            break

c = pow(bytes_to_long(FLAG), e, N)

print(f"{N = }")
print(f"{e = }")
print(f"{c = }")