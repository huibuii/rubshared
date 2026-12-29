################################################################################
#                                                                              #
#                  DO NOT EDIT, RENAME, OR REMOVE THIS FILE                    #
#                                                                              #
#   This file is a core part of the assignment template. It must remain        #
#   exactly as provided for the tests to function correctly.                   #
#                                                                              #
#   Any changes to the code, filename, or file location will be ignored        #
#   for grading.                                                               #
#                                                                              #
#   Please ONLY modify the implementation details in the following files:      #
#     1. a53.py                                                                #
#     2. kasumi.py                                                             #
#                                                                              #
################################################################################

from requests import get

_API_ENDPOINT = "http://cloud.nds.rub.de:40055"
_IDX_KEY_SCHEDULE = 0
_IDX_FL = 1
_IDX_FI = 2
_IDX_FO = 3
_IDX_F = 4
_IDX_ENCRYPT = 5
_IDX_DECRYPT = 6
_KASUMI_STUB_CALLED = [False] * 7


def any_stub_called() -> bool:
    return any(_KASUMI_STUB_CALLED)


def reset_stub_called() -> None:
    global _KASUMI_STUB_CALLED
    _KASUMI_STUB_CALLED = [False] * 7


def kasumi_key_schedule_stub(
    K: int,
) -> tuple[
    list[tuple[int, int]], list[tuple[int, int, int]], list[tuple[int, int, int]]
]:
    _KASUMI_STUB_CALLED[_IDX_KEY_SCHEDULE] = True
    resp = get(f"{_API_ENDPOINT}/kasumi/key_schedule?K={K:032X}").json()
    if "error" in resp:
        raise ValueError(f"API Error: {resp['error']}")
    KL = []
    KO = []
    KI = []
    for i in range(8):
        KL.append(
            (int(resp["data"]["KL"][i][0], 16), int(resp["data"]["KL"][i][1], 16))
        )
        KO.append(
            (
                int(resp["data"]["KO"][i][0], 16),
                int(resp["data"]["KO"][i][1], 16),
                int(resp["data"]["KO"][i][2], 16),
            )
        )
        KI.append(
            (
                int(resp["data"]["KI"][i][0], 16),
                int(resp["data"]["KI"][i][1], 16),
                int(resp["data"]["KI"][i][2], 16),
            )
        )
    return KL, KO, KI


def kasumi_key_schedule_stub_called() -> bool:
    return _KASUMI_STUB_CALLED[_IDX_KEY_SCHEDULE]


def kasumi_fl_stub(I: int, KLi: tuple[int, int]) -> int:
    _KASUMI_STUB_CALLED[_IDX_FL] = True
    resp = get(
        f"{_API_ENDPOINT}/kasumi/fl?I={I:08X}&KLi={KLi[0]:04X}{KLi[1]:04X}"
    ).json()
    if "error" in resp:
        raise ValueError(f"API Error: {resp['error']}")
    return int(resp["data"]["O"], 16)


def kasumi_fl_stub_called() -> bool:
    return _KASUMI_STUB_CALLED[_IDX_FL]


def kasumi_fi_stub(I: int, KIij: int) -> int:
    _KASUMI_STUB_CALLED[_IDX_FI] = True
    resp = get(f"{_API_ENDPOINT}/kasumi/fi?I={I:04X}&KIij={KIij:04X}").json()
    if "error" in resp:
        raise ValueError(f"API Error: {resp['error']}")
    return int(resp["data"]["O"], 16)


def kasumi_fi_stub_called() -> bool:
    return _KASUMI_STUB_CALLED[_IDX_FI]


def kasumi_fo_stub(I: int, KOi: tuple[int, int, int], KIi: tuple[int, int, int]) -> int:
    _KASUMI_STUB_CALLED[_IDX_FO] = True
    resp = get(
        f"{_API_ENDPOINT}/kasumi/fo?I={I:08X}&KOi={KOi[0]:04X}{KOi[1]:04X}{KOi[2]:04X}&KIi={KIi[0]:04X}{KIi[1]:04X}{KIi[2]:04X}"
    ).json()
    if "error" in resp:
        raise ValueError(f"API Error: {resp['error']}")
    return int(resp["data"]["O"], 16)


def kasumi_fo_stub_called() -> bool:
    return _KASUMI_STUB_CALLED[_IDX_FO]


def kasumi_f_stub(
    i: int,
    I: int,
    KLi: tuple[int, int],
    KOi: tuple[int, int, int],
    KIi: tuple[int, int, int],
) -> int:
    _KASUMI_STUB_CALLED[_IDX_F] = True
    resp = get(
        f"{_API_ENDPOINT}/kasumi/f?i={i}&I={I:08X}&KLi={KLi[0]:04X}{KLi[1]:04X}&KOi={KOi[0]:04X}{KOi[1]:04X}{KOi[2]:04X}&KIi={KIi[0]:04X}{KIi[1]:04X}{KIi[2]:04X}"
    ).json()
    if "error" in resp:
        raise ValueError(f"API Error: {resp['error']}")
    return int(resp["data"]["O"], 16)


def kasumi_f_stub_called() -> bool:
    return _KASUMI_STUB_CALLED[_IDX_F]


def kasumi_encrypt_stub(K: int, pt: int) -> int:
    _KASUMI_STUB_CALLED[_IDX_ENCRYPT] = True
    resp = get(f"{_API_ENDPOINT}/kasumi/encrypt?P={pt:016X}&K={K:032X}").json()
    if "error" in resp:
        raise ValueError(f"API Error: {resp['error']}")
    return int(resp["data"]["C"], 16)


def kasumi_encrypt_stub_called() -> bool:
    return _KASUMI_STUB_CALLED[_IDX_ENCRYPT]


def kasumi_decrypt_stub(K: int, ct: int) -> int:
    _KASUMI_STUB_CALLED[_IDX_DECRYPT] = True
    resp = get(f"{_API_ENDPOINT}/kasumi/decrypt?C={ct:016X}&K={K:032X}").json()
    if "error" in resp:
        raise ValueError(f"API Error: {resp['error']}")
    return int(resp["data"]["P"], 16)


def kasumi_decrypt_stub_called() -> bool:
    return _KASUMI_STUB_CALLED[_IDX_DECRYPT]
