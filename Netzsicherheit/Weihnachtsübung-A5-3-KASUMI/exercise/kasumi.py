try:
    from .stub import *
except ImportError:
    from stub import *


class Kasumi:
    def __init__(self, key: bytes) -> None:
        """
        Initializes a new KASUMI cipher object with the given secret key.
        :param key: 128-bit secret key
        """
        if len(key) != 16:
            raise ValueError("k must be 128 bits")
        self._K = int.from_bytes(key, byteorder="big")

        # Round subkeys (initialized by self._key_schedule())
        # 32-bit round subkeys as tuples of two 16-bit values for the FL function
        self._KL = [(0x0000, 0x0000) for _ in range(8)]
        # 48-bit round subkeys as tuples of three 16-bit values for the FO function
        self._KO = [(0x0000, 0x0000, 0x0000) for _ in range(8)]
        # 48-bit round subkeys as tuples of three 16-bit values for the FI function
        self._KI = [(0x0000, 0x0000, 0x0000) for _ in range(8)]

        # Populate self.KLi, self.KOi, and self.KIi from self.K
        self._key_schedule()

    def _key_schedule(self) -> None:
        """
        KASUMI's key schedule
        """
        def rotl(x: int, n: int) -> int:
            """Rotates a 16-bit value left by n bits."""
            bits = format(x, "016b")
            return int(bits[n:] + bits[:n], 2)


        C = 0x0123456789ABCDEFFEDCBA9876543210
        K_sharp = self._K ^ C
        K_sharp_bits = format(K_sharp, "0128b")

        K_bits = format(self._K, "0128b")

        K = {}
        K[0] = int(K_bits[:16], 2)
        K[1] = int(K_bits[16:32], 2)
        K[2] = int(K_bits[32:48], 2)
        K[3] = int(K_bits[48:64], 2)
        K[4] = int(K_bits[64:80], 2)
        K[5] = int(K_bits[80:96], 2)
        K[6] = int(K_bits[96:112], 2)
        K[7] = int(K_bits[112:], 2)

        K_sharp_blocks = {}
        K_sharp_blocks[0] = int(K_sharp_bits[:16], 2)
        K_sharp_blocks[1] = int(K_sharp_bits[16:32], 2)
        K_sharp_blocks[2] = int(K_sharp_bits[32:48], 2)
        K_sharp_blocks[3] = int(K_sharp_bits[48:64], 2)
        K_sharp_blocks[4] = int(K_sharp_bits[64:80], 2)
        K_sharp_blocks[5] = int(K_sharp_bits[80:96], 2)
        K_sharp_blocks[6] = int(K_sharp_bits[96:112], 2)
        K_sharp_blocks[7] = int(K_sharp_bits[112:], 2)

        # KL: two subkeys per round (round 1 is stored at index 0)
        self._KL[0] = (rotl(K[0], 2), K_sharp_blocks[2])
        self._KL[1] = (rotl(K[1], 2), K_sharp_blocks[3])
        self._KL[2] = (rotl(K[2], 2), K_sharp_blocks[4])
        self._KL[3] = (rotl(K[3], 2), K_sharp_blocks[5])
        self._KL[4] = (rotl(K[4], 2), K_sharp_blocks[6])
        self._KL[5] = (rotl(K[5], 2), K_sharp_blocks[7])
        self._KL[6] = (rotl(K[6], 2), K_sharp_blocks[0])
        self._KL[7] = (rotl(K[7], 2), K_sharp_blocks[1])

        # KO: three subkeys per round
        self._KO[0] = (rotl(K[1], 7), rotl(K[5], 10), rotl(K[6], 15))
        self._KO[1] = (rotl(K[2], 7), rotl(K[6], 10), rotl(K[7], 15))
        self._KO[2] = (rotl(K[3], 7), rotl(K[7], 10), rotl(K[0], 15))
        self._KO[3] = (rotl(K[4], 7), rotl(K[0], 10), rotl(K[1], 15))
        self._KO[4] = (rotl(K[5], 7), rotl(K[1], 10), rotl(K[2], 15))
        self._KO[5] = (rotl(K[6], 7), rotl(K[2], 10), rotl(K[3], 15))
        self._KO[6] = (rotl(K[7], 7), rotl(K[3], 10), rotl(K[4], 15))
        self._KO[7] = (rotl(K[0], 7), rotl(K[4], 10), rotl(K[5], 15))

        # KI: three subkeys per round
        self._KI[0] = (K_sharp_blocks[5], K_sharp_blocks[4], K_sharp_blocks[7])
        self._KI[1] = (K_sharp_blocks[6], K_sharp_blocks[5], K_sharp_blocks[0])
        self._KI[2] = (K_sharp_blocks[7], K_sharp_blocks[6], K_sharp_blocks[1])
        self._KI[3] = (K_sharp_blocks[0], K_sharp_blocks[7], K_sharp_blocks[2])
        self._KI[4] = (K_sharp_blocks[1], K_sharp_blocks[0], K_sharp_blocks[3])
        self._KI[5] = (K_sharp_blocks[2], K_sharp_blocks[1], K_sharp_blocks[4])
        self._KI[6] = (K_sharp_blocks[3], K_sharp_blocks[2], K_sharp_blocks[5])
        self._KI[7] = (K_sharp_blocks[4], K_sharp_blocks[3], K_sharp_blocks[6])

    @staticmethod
    def _f(
        i: int,
        I: int,
        KLi: tuple[int, int],
        KOi: tuple[int, int, int],
        KIi: tuple[int, int, int],
    ) -> int:
        """
        KASUMI's round function f_i
        :param i: current round number (1 to 8)
        :param I: 32-bit input I
        :param KLi: 32-bit subkey KL_i for the current round as tuple of two 16-bit values for the FL function
        :param KOi: 48-bit subkey KO_i for the current round as tuple of three 16-bit values for the FO function
        :param KIi: 48-bit subkey KI_i for the current round as tuple of three 16-bit values for the FI function
        :return: 32-bit output O
        """

        if i % 2 == 1:
            O = Kasumi._FO(Kasumi._FL(I, KLi), KOi, KIi)
        else:
            O = Kasumi._FL(Kasumi._FO(I, KOi, KIi), KLi)


        return O





    @staticmethod
    def _FL(I: int, KLi: tuple[int, int]) -> int:
        """
        KASUMI's FL function
        :param I: 32-bit data input I
        :param KLi: 32-bit subkey KL_i as a tuple of two 16-bit values KL_i,1, KL_i,2
        :return: 32-bit output FL(I, KL_i)
        """

        bits = format(I, "032b")
        L = int(bits[:16], 2)
        R = int(bits[16:], 2)
        KLi_1 = KLi[0]
        KLi_2 = KLi[1]

        x = format(L & KLi_1, "016b")
        R_sharp = R ^ int(x[2:] + x[:2], 2)

        y = format(R_sharp | KLi_2, "016b")
        L_sharp = L ^ int(y[2:] + y[:2], 2)

        O = format(L_sharp, "016b") + format(R_sharp, "016b")
        return int(O, 2)


    @staticmethod
    def _FI(I: int, KIij: int) -> int:
        """
        KASUMI's FI function

        :param I: 16-bit data input I
        :param KIij: 16-bit subkey KI_i,j
        :return: 16-bit output FI(I, KI_i,j)
        """
        bits = format(I, "016b")
        L_0 = int(bits[:9], 2)
        R_0 = int(bits[9:], 2)
        KIij_bits = format(KIij, "016b")
        KIij_1 = int(KIij_bits[:7], 2)
        KIij_2 = int(KIij_bits[7:], 2)
        L_1 = R_0
        R_1 = Kasumi._S9[L_0] ^ R_0
        L_2 = R_1 ^ KIij_2
        R_2 = Kasumi._S7[L_1] ^ (R_1 & 0x7F) ^ KIij_1
        L_3 = R_2
        R_3 = Kasumi._S9[L_2] ^ R_2
        L_4 = Kasumi._S7[L_3] ^ (R_3 & 0x7F)
        R_4 = R_3

        O = format(L_4, "07b") + format(R_4, "09b")
        return int(O, 2)


    @staticmethod
    def _FO(I: int, KOi: tuple[int, int, int], KIi: tuple[int, int, int]) -> int:
        """
        KASUMI's FO function

        :param I: 32-bit data input I
        :param KOi: 48-bit subkey KO_i as a tuple of three 16-bit values KO_i,1, KO_i,2, KO_i,3
        :param KIi: 48-bit subkey KI_i as a tuple of three 16-bit values KI_i,1, KI_i,2, KI_i,3
        :return: 32-bit output FO(I, KO_i, KI_i)
        """

        bits = format(I, "032b")
        R = {}
        L = {}
        L[0] = int(bits[:16], 2)
        R[0] = int(bits[16:], 2)


        for j in range(1, 4):

            R[j] = Kasumi._FI(L[j-1] ^ KOi[j-1], KIi[j-1]) ^ R[j-1]
            L[j] = R[j-1]

        O = format(L[3], "016b") + format(R[3], "016b")
        return int(O, 2)




    def encrypt(self, pt: bytes) -> bytes:
        """
        Encrypts a single 64-bit block using the KASUMI cipher instance.
        :param pt: 64-bit plaintext block
        :return: 64-bit ciphertext block
        """
        if len(pt) != 8:
            raise ValueError("block must be 64 bits long")
        pt = int.from_bytes(pt, byteorder="big")
        ct = self._encrypt(pt)
        return int.to_bytes(ct, length=8, byteorder="big")

    def _encrypt(self, pt: int) -> int:
        """
        Encrypts a single 64-bit block using the KASUMI cipher instance.
        :param pt: 64-bit plaintext block as int
        :return: 64-bit ciphertext block as int
        """

        R = {}
        L = {}
        Pbits = format(pt, "064b")
        L[0] = int(Pbits[:32], 2)
        R[0] = int(Pbits[32:], 2)


        for i in range(1,9):
            R[i] = L[i-1]
            L[i] = R[i-1] ^ Kasumi._f(i, L[i-1], self._KL[i-1], self._KO[i-1], self._KI[i-1])

        O = format(L[8], "032b") + format(R[8], "032b")

        return int(O, 2)


    def decrypt(self, ct: bytes) -> bytes:
        """
        Decrypts a single 64-bit block using the KASUMI cipher instance.
        :param ct: 64-bit ciphertext block
        :return: 64-bit plaintext block
        """
        if len(ct) != 8:
            raise ValueError("block must be 64 bits long")
        ct = int.from_bytes(ct, byteorder="big")
        pt = self._decrypt(ct)
        return int.to_bytes(pt, length=8, byteorder="big")

    def _decrypt(self, ct: int) -> int:
        """
        Decrypts a single 64-bit block using the KASUMI cipher instance.
        :param ct: 64-bit ciphertext block as int
        :return: 64-bit plaintext block as int
        """
        L = {}
        R = {}
        ctbits = format(ct, "064b")
        L[8] = int(ctbits[:32], 2)
        R[8] = int(ctbits[32:], 2)

        for i in range(8, 0, -1):
            L[i-1] = R[i]
            R[i-1] = L[i] ^ Kasumi._f(i, L[i-1], self._KL[i-1], self._KO[i-1], self._KI[i-1])

        O = format(L[0], "032b") + format(R[0], "032b")

        return int(O, 2)

    # fmt: off
    """
    KASUMI's S-Box S7
    """
    _S7 = (
        57, 112, 45, 21, 85, 34, 27, 35, 105, 18, 123, 63, 46, 81, 102, 71,
        14, 5, 73, 126, 19, 40, 31, 64, 118, 111, 20, 56, 52, 110, 23, 0,
        4, 78, 92, 119, 86, 32, 37, 121, 24, 100, 49, 10, 51, 44, 82, 1,
        127, 66, 30, 75, 62, 67, 106, 70, 89, 39, 16, 101, 17, 7, 99, 125,
        107, 124, 29, 74, 41, 87, 91, 120, 22, 84, 59, 55, 60, 116, 9, 96,
        65, 53, 72, 43, 47, 13, 28, 88, 69, 25, 76, 26, 115, 6, 12, 68,
        103, 93, 113, 109, 3, 2, 11, 61, 98, 48, 90, 42, 104, 36, 15, 80,
        108, 114, 8, 54, 50, 77, 79, 38, 83, 117, 95, 58, 33, 122, 97, 94,
    )

    """
    KASUMI's S-Box S9
    """
    _S9 = (
        160, 406, 141, 129, 180, 430, 95, 223, 374, 55, 148, 405, 171, 496, 337, 139,
        275, 134, 131, 118, 504, 54, 228, 350, 221, 410, 353, 317, 226, 281, 64, 241,
        277, 59, 90, 154, 12, 250, 269, 438, 215, 25, 447, 445, 305, 500, 465, 140,
        97, 50, 287, 483, 205, 195, 499, 15, 58, 93, 6, 181, 251, 91, 67, 507,
        217, 122, 327, 124, 3, 401, 402, 404, 263, 435, 411, 209, 414, 491, 63, 487,
        339, 373, 69, 471, 434, 423, 495, 0, 427, 461, 39, 475, 137, 440, 87, 168,
        188, 119, 292, 314, 296, 498, 113, 508, 328, 356, 112, 474, 40, 142, 352, 216,
        73, 182, 51, 101, 220, 46, 452, 230, 176, 164, 272, 128, 99, 1, 92, 74,
        231, 239, 26, 311, 14, 421, 132, 204, 158, 191, 395, 300, 407, 424, 448, 415,
        286, 323, 502, 23, 246, 213, 133, 24, 84, 288, 307, 111, 497, 166, 197, 478,
        273, 240, 412, 257, 4, 363, 469, 104, 41, 420, 77, 377, 326, 379, 202, 360,
        44, 110, 42, 207, 235, 62, 108, 387, 126, 442, 65, 490, 325, 222, 318, 72,
        130, 48, 459, 467, 135, 82, 214, 7, 429, 224, 193, 450, 358, 372, 106, 295,
        409, 245, 324, 466, 397, 5, 183, 376, 308, 428, 463, 367, 385, 165, 338, 331,
        56, 266, 336, 264, 184, 481, 68, 31, 208, 365, 349, 392, 364, 477, 37, 505,
        375, 458, 357, 163, 57, 390, 302, 20, 146, 432, 394, 32, 17, 279, 460, 98,
        313, 200, 121, 444, 218, 457, 329, 322, 304, 509, 100, 343, 293, 173, 268, 320,
        102, 290, 453, 449, 446, 294, 482, 157, 301, 441, 492, 501, 260, 298, 229, 341,
        380, 399, 436, 247, 494, 88, 22, 70, 96, 462, 256, 297, 161, 9, 238, 384,
        85, 433, 403, 153, 80, 18, 315, 120, 417, 16, 255, 472, 252, 33, 34, 464,
        172, 408, 89, 510, 115, 244, 49, 312, 243, 431, 383, 258, 30, 190, 389, 388,
        342, 332, 422, 174, 437, 276, 78, 196, 75, 259, 19, 361, 186, 52, 11, 351,
        371, 511, 225, 45, 418, 506, 79, 334, 125, 147, 378, 391, 155, 400, 185, 333,
        282, 66, 369, 493, 179, 83, 27, 485, 187, 355, 486, 439, 473, 199, 178, 189,
        335, 38, 262, 170, 382, 211, 169, 479, 278, 393, 236, 175, 416, 151, 249, 289,
        94, 10, 109, 152, 480, 123, 127, 468, 348, 413, 233, 396, 283, 381, 253, 503,
        370, 303, 306, 13, 28, 270, 145, 310, 35, 232, 177, 150, 419, 2, 107, 117,
        53, 280, 359, 265, 309, 206, 167, 227, 162, 451, 271, 425, 267, 489, 455, 71,
        47, 254, 60, 103, 426, 470, 192, 398, 212, 8, 346, 201, 248, 159, 285, 149,
        136, 61, 156, 345, 261, 198, 21, 484, 203, 144, 330, 476, 454, 81, 443, 354,
        242, 76, 234, 347, 319, 105, 143, 340, 456, 316, 237, 219, 488, 36, 114, 86,
        284, 210, 194, 299, 386, 368, 344, 321, 116, 362, 366, 274, 43, 138, 29, 291,
    )
