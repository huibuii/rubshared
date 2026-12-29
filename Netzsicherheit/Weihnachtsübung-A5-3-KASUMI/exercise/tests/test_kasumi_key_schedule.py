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

from inspect import signature
from os import path
from random import randint
from time import time

import pytest

from .. import stub
from ..kasumi import Kasumi


def _uses_stub() -> bool:
    """
    Check if the KASUMI key schedule stub was used
    :return: True if the KASUMI key schedule stub was used, False otherwise
    """
    stub.reset_stub_called()
    Kasumi(0x0.to_bytes(16, byteorder="big"))
    return stub.kasumi_key_schedule_stub_called()


def _load_test_vectors() -> list[
    tuple[
        int,
        tuple[
            tuple[tuple[int, int]],
            tuple[tuple[int, int, int]],
            tuple[tuple[int, int, int]],
        ],
    ]
]:
    """
    Load KASUMI key schedule test vectors from vectors/kasumi_key_schedule.csv
    :return: List of test vectors as tuples (K, (KL, KO, KI))
    """
    vectors = []
    with open(f"{path.dirname(__file__)}/vectors/kasumi_key_schedule.csv", "r") as f:
        next(f)
        for line in f:
            if line.startswith("#") or line.strip() == "":
                continue
            parts = line.strip().split(",")
            K = int(parts[0], 16)
            KL = []
            KO = []
            KI = []
            for i in range(8):
                KL.append((int(parts[1 + i * 2], 16), int(parts[2 + i * 2], 16)))
            for i in range(8):
                KO.append(
                    (
                        int(parts[17 + i * 3], 16),
                        int(parts[18 + i * 3], 16),
                        int(parts[19 + i * 3], 16),
                    )
                )
            for i in range(8):
                KI.append(
                    (
                        int(parts[41 + i * 3], 16),
                        int(parts[42 + i * 3], 16),
                        int(parts[43 + i * 3], 16),
                    )
                )
            vectors.append((K, (KL, KO, KI)))
    return vectors


def _generate_random_input() -> int:
    """
    Generate a random test vector for KASUMI key schedule
    :return: Random key K
    """
    K = randint(0, 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF)
    return K


@pytest.mark.dependency()
def test_key_schedule_stub_not_called() -> None:
    """
    Test that the KASUMI key schedule stub is not called when the key schedule is invoked
    """
    assert not _uses_stub(), "Key schedule uses stub implementation"


@pytest.mark.dependency()
def test_key_schedule_interface() -> None:
    """
    Test that the KASUMI key schedule has the correct interface
    """
    sig = signature(Kasumi.__init__)
    assert (
        len(sig.parameters) == 2
    ), "Key schedule does not have exactly two parameters, including self"
    params = list(sig.parameters.values())
    assert (
        params[0].name == "self"
    ), "First parameter of key schedule is not named 'self'"
    assert params[1].name == "key", "Parameter of key schedule is not named 'key'"
    assert (
        params[1].annotation == bytes
    ), "Parameter of key schedule is not annotated as bytes"
    assert (
        sig.return_annotation is None
    ), "Key schedule does not have return annotation None"
    # Also check the internal _key_schedule method
    sig = signature(Kasumi._key_schedule)
    assert (
        len(sig.parameters) == 1
    ), "Key schedule method does not have exactly one parameter, including self"
    params = list(sig.parameters.values())
    assert (
        params[0].name == "self"
    ), "Parameter of key schedule method is not named 'self'"
    assert (
        sig.return_annotation is None
    ), "Key schedule method does not have return annotation None"


@pytest.mark.dependency(depends=["test_key_schedule_stub_not_called"])
def test_key_schedule_bit_lengths() -> None:
    """
    Test that the KASUMI key schedule produces subkeys of correct bit lengths
    """
    instance = Kasumi(0x0.to_bytes(16, byteorder="big"))
    KL, KO, KI = instance._KL, instance._KO, instance._KI
    for i in range(8):
        for j in range(3):
            if j < 2:
                assert (
                    KL[i][j].bit_length() <= 16
                ), f"KL round {i + 1} part {j + 1} exceeds 16 bits"
            assert (
                KO[i][j].bit_length() <= 16
            ), f"KO round {i + 1} part {j + 1} exceeds 16 bits"
            assert (
                KI[i][j].bit_length() <= 16
            ), f"KI round {i + 1} part {j + 1} exceeds 16 bits"


@pytest.mark.dependency(depends=["test_key_schedule_stub_not_called"])
def test_key_schedule_does_not_raise(subtests) -> None:
    """
    Use 1000 random keys to test that the KASUMI key schedule does not raise any exceptions
    """
    for _ in range(1000):
        K = _generate_random_input()
        with subtests.test(K="%032X" % K):
            try:
                Kasumi(K.to_bytes(16, byteorder="big"))
            except Exception as e:
                pytest.fail(f"Key schedule raised an exception: {e}")


@pytest.mark.dependency(
    depends=["test_key_schedule_stub_not_called", "test_key_schedule_bit_lengths"]
)
def test_key_schedule_correctness(subtests) -> None:
    """
    Test KASUMI key schedule against a set of test vectors
    """
    vectors = _load_test_vectors()
    for vector in vectors:
        with subtests.test(K="%032X" % vector[0]):
            instance = Kasumi(vector[0].to_bytes(16, byteorder="big"))
            KL, KO, KI = instance._KL, instance._KO, instance._KI
            for i in range(8):
                assert (
                    "%04X%04X" % KL[i] == "%04X%04X" % vector[1][0][i]
                ), f"KL round {i + 1} does not match expected value"
                assert (
                    "%04X%04X%04X" % KO[i] == "%04X%04X%04X" % vector[1][1][i]
                ), f"KO round {i + 1} does not match expected value"
                assert (
                    "%04X%04X%04X" % KI[i] == "%04X%04X%04X" % vector[1][2][i]
                ), f"KI round {i + 1} does not match expected value"


@pytest.mark.dependency(depends=["test_key_schedule_correctness"])
def test_key_schedule_performance() -> None:
    """
    Test KASUMI key schedule performance by measuring the time taken to perform 100000 key schedules
    """
    vectors = [_generate_random_input() for _ in range(100000)]
    start_time = time()
    for K in vectors:
        Kasumi(K.to_bytes(16, byteorder="big"))
    end_time = time()
    duration = end_time - start_time
    print(
        f"KASUMI key schedule performance: {duration:.6f} seconds for 100000 key schedules ({100000 / duration:.4f} key schedules/second)"
    )
