from a53 import A53


CT      = 0xE09B25E9F16BA53E85A04BB17C34AC64D8F6A02E1E3DB3FE80D15CCCE
K_c     = bytes.fromhex("A5D8B838226A9E5C")
COUNT   = 0x0CD2CE

block1, block2 = A53(K_c).keystream(COUNT)
ks = int(format(block1, "0114b") + format(block2, "0114b"), 2)

bits = format(CT ^ ks, "0228b")

out = ""

for i in range(0, 224, 8):
    out += chr(int(bits[i:i + 8], 2))


print(out.split("\x00"))
