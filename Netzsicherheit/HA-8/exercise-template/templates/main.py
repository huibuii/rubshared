# TODO Your Imports here

# Simple test case
pcapPath = "pcaps/ikev1-psk-main-mode-complete.pcapng"
dictPath = "dict/list-simple.txt"
# required diffie hellman secret of the responder (attacker)
dhSecret = binascii.unhexlify("151beecaf97f113ac8a9680230bbda0df278f61063a16907787d2aa0f348201c19cdd1a7b1e5040cd5bed0d82b7b3ebadb4b5a6e5584c4b426f05abaa9b57394cbc581354839b6ff6c2c2960c4f5ec8c7552251634dea1f7a0085431d45e1a158ef829ada2362ba8da16a92d56a837939931a980cdf38d16425d7a5346a31079")

# Hard case
#pcapPath = "pcaps/ikev1-psk-main-mode-incomplete.pcapng"
#dictPath = "dict/list.txt"
#dhSecret = binascii.unhexlify("34B52971CD61F18048EE97D20DA488A4634125F300DC2D1F470BDBB68B989FB999A2721328084C165CBEBDCA0C08B516799132B8F647AE46BD2601028EC7E3954AAF612828826A031FF08B7AE4057CAE0ADB51453BAAE84691705E913BA95067B816385C37D2BD85701501F94A1AA27FFC20A9546EC9DEFF8A1CB33588819A55")

# idHex  = ...||PayloadLength||IDType||ProtocolID||Port||IPAddress
idHex = "0800000c01000000c0a80064"
idPlainValue = binascii.unhexlify(idHex)
idLength = idHex.__len__()


def bytesToHex():
    # TODO your code here

def computeKey():
    # TODO your code here

def deriveKeys():
    # TODO your code here

# IV is computed via the SHA1 hash of the Key Exchange parameter
# /* initial IV = hash(g^xi | g^xr) */
def computeIV(initKeX,respKeX):
    # TODO your code here

if __name__ == '__main__':
    # TODO
    # 1. open pcap
    # 2. get required values
    # 3. read dict line by line
    # 4. compute keys, decrypt encrypted data and compare IDPlainValue 
