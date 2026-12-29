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
    Check if the KASUMI FO stub was used
    :return: True if the KASUMI FO stub was used, False otherwise
    """
    stub.reset_stub_called()
    Kasumi._FO(0x00000000, (0x0000, 0x0000, 0x0000), (0x0000, 0x0000, 0x0000))
    return stub.kasumi_fo_stub_called()


def _uses_any_stub() -> bool:
    """
    Check if any KASUMI stub was used
    :return: True if any KASUMI stub was used, False otherwise
    """
    stub.reset_stub_called()
    Kasumi._FO(0x00000000, (0x0000, 0x0000, 0x0000), (0x0000, 0x0000, 0x0000))
    return stub.any_stub_called()


def _load_test_vectors() -> (
    list[tuple[int, tuple[int, int, int], tuple[int, int, int], int]]
):
    """
    Load KASUMI FO test vectors from vectors/kasumi_fo.csv
    :return: List of test vectors as tuples (I, KOi, KIi, expected)
    """
    vectors = []
    with open(f"{path.dirname(__file__)}/vectors/kasumi_fo.csv", "r") as f:
        next(f)
        for line in f:
            if line.startswith("#") or line.strip() == "":
                continue
            parts = line.strip().split(",")
            I = int(parts[0], 16)
            KOi = (int(parts[1], 16), int(parts[2], 16), int(parts[3], 16))
            KIi = (int(parts[4], 16), int(parts[5], 16), int(parts[6], 16))
            expected = int(parts[7], 16)
            vectors.append((I, KOi, KIi, expected))
    return vectors


def _generate_random_input() -> tuple[int, tuple[int, int, int], tuple[int, int, int]]:
    """
    Generate a random test vector for KASUMI FO function
    :return: Tuple (I, KOi, KIi)
    """
    I = randint(0, 0xFFFFFFFF)
    KOi = (
        randint(0, 0xFFFF),
        randint(0, 0xFFFF),
        randint(0, 0xFFFF),
    )
    KIi = (
        randint(0, 0xFFFF),
        randint(0, 0xFFFF),
        randint(0, 0xFFFF),
    )
    return I, KOi, KIi


@pytest.mark.dependency()
def test_fo_stub_not_called() -> None:
    """
    Test that the KASUMI FO stub is not called when the FO function is invoked
    """
    assert not _uses_stub(), "FO function uses stub implementation"


@pytest.mark.dependency()
def test_fo_interface() -> None:
    """
    Test that the KASUMI FO function has the correct interface
    """
    sig = signature(Kasumi._FO)
    assert (
        len(sig.parameters) == 3
    ), "FO function does not have exactly three parameters"
    params = list(sig.parameters.values())
    assert params[0].name == "I", "First parameter of FO function is not named 'I'"
    assert (
        params[0].annotation == int
    ), "First parameter of FO function is not annotated as int"
    assert params[1].name == "KOi", "Second parameter of FO function is not named 'KOi'"
    assert (
        params[1].annotation == tuple[int, int, int]
    ), "Second parameter of FO function is not annotated as tuple[int, int, int]"
    assert params[2].name == "KIi", "Third parameter of FO function is not named 'KIi'"
    assert (
        params[2].annotation == tuple[int, int, int]
    ), "Third parameter of FO function is not annotated as tuple[int, int, int]"
    assert (
        sig.return_annotation == int
    ), "FO function does not have return annotation int"


@pytest.mark.dependency(depends=["test_fo_interface"])
def test_fo_returns_int() -> None:
    """
    Test that the KASUMI FO function returns an integer
    """
    I, KOi, KIi = _generate_random_input()
    result = Kasumi._FO(I, KOi, KIi)
    assert isinstance(result, int), "FO function did not return an integer"


@pytest.mark.dependency(depends=["test_fo_stub_not_called", "test_fo_returns_int"])
def test_fo_output_bit_length() -> None:
    """
    Test that the KASUMI FO function returns a 32-bit integer
    """
    I, KOi, KIi = _generate_random_input()
    result = Kasumi._FO(I, KOi, KIi)
    assert (
        result.bit_length() <= 32
    ), "FO function returned an integer larger than 32 bits"


@pytest.mark.dependency(depends=["test_fo_stub_not_called"])
def test_fo_does_not_raise(subtests) -> None:
    """
    Use 1000 random inputs (reduced to 5 when stubs are used) to test that the KASUMI FO function does not raise any exceptions
    """
    iterations = 1000
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing iterations to 5 for testing"
        )
        iterations = 5
    for _ in range(iterations):
        I, KOi, KIi = _generate_random_input()
        with subtests.test(
            I="%08X" % I,
            KOi="(%04X, %04X, %04X)" % KOi,
            KIi="(%04X, %04X, %04X)" % KIi,
        ):
            try:
                Kasumi._FO(I, KOi, KIi)
            except Exception as e:
                pytest.fail(f"FO function raised an exception: {e}")


@pytest.mark.dependency(
    depends=["test_fo_stub_not_called", "test_fo_output_bit_length"]
)
def test_fo_correctness(subtests) -> None:
    """
    Test KASUMI FO function against a set of test vectors. Only the first five vectors are tested if stubs are in use.
    """
    vectors = _load_test_vectors()
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing test vectors to first 5 for correctness testing"
        )
        vectors = vectors[:5]
    for vector in vectors:
        with subtests.test(
            I="%08X" % vector[0],
            KOi="(%04X, %04X, %04X)" % vector[1],
            KIi="(%04X, %04X, %04X)" % vector[2],
        ):
            actual = Kasumi._FO(vector[0], vector[1], vector[2])
            assert (
                "%08X" % actual == "%08X" % vector[3]
            ), "FO output does not match expected value"


@pytest.mark.dependency(depends=["test_fo_correctness"])
def test_fo_performance() -> None:
    """
    Test KASUMI FO function performance by measuring the time taken to perform 100000 calls
    """
    if _uses_any_stub():
        pytest.skip("Some KASUMI stubs are used, skipping performance test")
    vectors = [_generate_random_input() for _ in range(100000)]
    start_time = time()
    for vector in vectors:
        Kasumi._FO(vector[0], vector[1], vector[2])
    end_time = time()
    duration = end_time - start_time
    print(
        f"KASUMI FO function performance: {duration:.6f} seconds for 100000 calls ({100000 / duration:.4f} calls/second)"
    )
