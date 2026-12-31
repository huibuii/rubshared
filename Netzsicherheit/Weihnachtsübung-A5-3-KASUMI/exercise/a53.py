try:
    from .kasumi import Kasumi
except ImportError:
    from kasumi import Kasumi
import math

class A53:
    def __init__(self, Kc: bytes):
        """
        Initializes a new A5/3 cipher object with the given secret key.
        :param Kc: 64 to 128-bit secret key (only whole bytes are supported by this implementation)
        """
        if len(Kc) < 8 or len(Kc) > 16:
            raise ValueError("k must be at between 64 and 128 bits")
        self.Kc = int.from_bytes(Kc + Kc, byteorder="big")
        self.Kc >>= 16 * (len(Kc) - 8)

    @staticmethod
    def _kgcore(ca: int, cb: int, cc: int, cd: int, ce: int, ck: int, cl: int) -> int:
        """
        A5/3's KGCORE function (TS 55.216 V6.2.0 Section 3)
        :param ca: 8-bit KGCORE input CA
        :param cb: 5-bit KGCORE input CB
        :param cc: 32-bit KGCORE input CC
        :param cd: 1-bit KGCORE input CD
        :param ce: 16-bit KGCORE input CE
        :param ck: 128-bit KGCORE input CK
        :param cl: number of output bits CL
        :return: CL-bit KGCORE output CO
        """
        KM = 0x55555555555555555555555555555555
        ca_bits = format(ca, "08b")
        cb_bits = format(cb, "05b")
        cc_bits = format(cc, "032b")
        cd_bits = format(cd, "01b")
        ce_bits = format(ce, "016b")

        K_sharp = ck ^ KM
        A_in = cc_bits + cb_bits + cd_bits + "00" + ca_bits + ce_bits

        cipher = Kasumi(K_sharp.to_bytes(16, "big"))
        A_out = cipher._encrypt(int(A_in, 2))


        KSB = {}
        KSB[0] = 0

        blocks = math.ceil(cl / 64)
        cipher = Kasumi(ck.to_bytes(16, "big"))
        for i in range(1, blocks + 1):
            KSB[i] = cipher._encrypt((A_out ^ (i-1)) ^ KSB[i-1])


        blocksleft = cl // 64
        rest = cl % 64
        c_0 = ""
        for i in range(1, blocksleft + 1):
            c_0 += format(KSB[i], "064b")

        if rest != 0:
            lastblock = format(KSB[blocksleft+1], "064b")
            c_0 += lastblock[:rest]

        return int(c_0, 2)






    def keystream(self, count: int) -> tuple[int, int]:
        """
        Generates 228 bits of A5/3 keystream for the given COUNT value separated into two blocks of 114 bits each.
        :param count: 32-bit COUNT value
        :return: tuple (BLOCK1, BLOCK2) of two 114-bit keystream blocks (228 bits total)
        """
        CA = 0x0F
        CB = 0x00
        CC = count
        CD = 0x00
        CE = 0x0000
        CK = self.Kc
        CL = 228

        out = self._kgcore(CA, CB, CC, CD, CE, CK, CL)
        out_bits = format(out, "0228b")

        block1 = int(out_bits[:114], 2)
        block2 = int(out_bits[114:], 2)

        return block1, block2