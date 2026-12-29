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
        # TODO: Implement A5/3's KGCORE function below.
        pass

    def keystream(self, count: int) -> tuple[int, int]:
        """
        Generates 228 bits of A5/3 keystream for the given COUNT value separated into two blocks of 114 bits each.
        :param count: 32-bit COUNT value
        :return: tuple (BLOCK1, BLOCK2) of two 114-bit keystream blocks (228 bits total)
        """
        # TODO: Implement A5/3's keystream generation below. The KGCORE function is implemented as self._kgcore.
        pass
