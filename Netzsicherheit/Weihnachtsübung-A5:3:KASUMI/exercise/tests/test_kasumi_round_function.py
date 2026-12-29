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
    Check if the KASUMI round function stub was used
    :return: True if the KASUMI round function stub was used, False otherwise
    """
    stub.reset_stub_called()
    Kasumi._f(
        1,
        0x00000000,
        (0x0000, 0x0000),
        (0x0000, 0x0000, 0x0000),
        (0x0000, 0x0000, 0x0000),
    )
    return stub.kasumi_f_stub_called()


def _uses_any_stub() -> bool:
    """
    Check if any KASUMI stub was used
    :return: True if any KASUMI stub was used, False otherwise
    """
    stub.reset_stub_called()
    Kasumi._f(
        1,
        0x00000000,
        (0x0000, 0x0000),
        (0x0000, 0x0000, 0x0000),
        (0x0000, 0x0000, 0x0000),
    )
    return stub.any_stub_called()


def _load_test_vectors() -> list[
    tuple[
        int,
        int,
        tuple[int, int],
        tuple[int, int, int],
        tuple[int, int, int],
        int,
    ]
]:
    """
    Load KASUMI round function test vectors from vectors/kasumi_round_function.csv
    :return: List of test vectors as tuples (i, I, KLi, KOi, KIi, expected)
    """
    vectors = []
    with open(f"{path.dirname(__file__)}/vectors/kasumi_round_function.csv", "r") as f:
        next(f)
        for line in f:
            if line.startswith("#") or line.strip() == "":
                continue
            parts = line.strip().split(",")
            i = int(parts[0])
            I = int(parts[1], 16)
            KLi = (int(parts[2], 16), int(parts[3], 16))
            KOi = (int(parts[4], 16), int(parts[5], 16), int(parts[6], 16))
            KIi = (int(parts[7], 16), int(parts[8], 16), int(parts[9], 16))
            expected = int(parts[10], 16)
            vectors.append((i, I, KLi, KOi, KIi, expected))
    return vectors


def _generate_random_input() -> (
    tuple[int, int, tuple[int, int], tuple[int, int, int], tuple[int, int, int]]
):
    """
    Generate a random test vector for KASUMI round function
    :return: Tuple (i, I, KLi, KOi, KIi)
    """
    i = randint(1, 8)
    I = randint(0, 0xFFFFFFFF)
    KLi = (randint(0, 0xFFFF), randint(0, 0xFFFF))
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
    return i, I, KLi, KOi, KIi


@pytest.mark.dependency()
def test_round_function_stub_not_called() -> None:
    """
    Test that the KASUMI round function stub is not called when the round function is invoked
    """
    assert not _uses_stub(), "round function uses stub implementation"


@pytest.mark.dependency()
def test_round_function_interface() -> None:
    """
    Test that the KASUMI round function has the correct interface
    """
    sig = signature(Kasumi._f)
    assert (
        len(sig.parameters) == 5
    ), "round function does not have exactly five parameters"
    params = list(sig.parameters.values())
    assert params[0].name == "i", "First parameter of round function is not named 'i'"
    assert (
        params[0].annotation == int
    ), "First parameter of round function is not annotated as int"
    assert params[1].name == "I", "Second parameter of round function is not named 'I'"
    assert (
        params[1].annotation == int
    ), "Second parameter of round function is not annotated as int"
    assert (
        params[2].name == "KLi"
    ), "Third parameter of round function is not named 'KLi'"
    assert (
        params[2].annotation == tuple[int, int]
    ), "Third parameter of round function is not annotated as tuple[int, int]"
    assert (
        params[3].name == "KOi"
    ), "Fourth parameter of round function is not named 'KOi'"
    assert (
        params[3].annotation == tuple[int, int, int]
    ), "Fourth parameter of round function is not annotated as tuple[int, int, int]"
    assert (
        params[4].name == "KIi"
    ), "Fifth parameter of round function is not named 'KIi'"
    assert (
        params[4].annotation == tuple[int, int, int]
    ), "Fifth parameter of round function is not annotated as tuple[int, int, int]"
    assert (
        sig.return_annotation == int
    ), "round function does not have return annotation int"


@pytest.mark.dependency(depends=["test_round_function_interface"])
def test_round_function_returns_int() -> None:
    """
    Test that the KASUMI round function returns an integer
    """
    i, I, KLi, KOi, KIi = _generate_random_input()
    result = Kasumi._f(i, I, KLi, KOi, KIi)
    assert isinstance(result, int), "round function did not return an integer"


@pytest.mark.dependency(
    depends=["test_round_function_stub_not_called", "test_round_function_returns_int"]
)
def test_round_function_output_bit_length() -> None:
    """
    Test that the KASUMI round function returns a 32-bit integer
    """
    i, I, KLi, KOi, KIi = _generate_random_input()
    result = Kasumi._f(i, I, KLi, KOi, KIi)
    assert (
        result.bit_length() <= 32
    ), "round function returned an integer larger than 32 bits"


@pytest.mark.dependency(depends=["test_round_function_stub_not_called"])
def test_round_function_does_not_raise(subtests) -> None:
    """
    Use 1000 random inputs (reduced to 5 when stubs are used) to test that the KASUMI round function does not raise any exceptions
    """
    iterations = 1000
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing iterations to 5 for testing"
        )
        iterations = 5
    for _ in range(iterations):
        i, I, KLi, KOi, KIi = _generate_random_input()
        with subtests.test(
            i=i,
            I="%08X" % I,
            KLi="(%04X, %04X)" % KLi,
            KOi="(%04X, %04X, %04X)" % KOi,
            KIi="(%04X, %04X, %04X)" % KIi,
        ):
            try:
                Kasumi._f(i, I, KLi, KOi, KIi)
            except Exception as e:
                pytest.fail(f"round function raised an exception: {e}")


@pytest.mark.dependency(
    depends=[
        "test_round_function_stub_not_called",
        "test_round_function_output_bit_length",
    ]
)
def test_round_function_correctness(subtests) -> None:
    """
    Test KASUMI round function against a set of test vectors. Only the first five vectors are tested if stubs are in use.
    """
    vectors = _load_test_vectors()
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing test vectors to first 5 for correctness testing"
        )
        vectors = vectors[:5]
    for vector in vectors:
        with subtests.test(
            i=vector[0],
            I="%08X" % vector[1],
            KLi="(%04X, %04X)" % vector[2],
            KOi="(%04X, %04X, %04X)" % vector[3],
            KIi="(%04X, %04X, %04X)" % vector[4],
        ):
            actual = Kasumi._f(vector[0], vector[1], vector[2], vector[3], vector[4])
            assert (
                "%08X" % actual == "%08X" % vector[5]
            ), "round function output does not match expected value"


@pytest.mark.dependency(depends=["test_round_function_correctness"])
def test_round_function_performance() -> None:
    """
    Test KASUMI round function performance by measuring the time taken to perform 100000 calls
    """
    if _uses_any_stub():
        pytest.skip("Some KASUMI stubs are used, skipping performance test")
    vectors = [_generate_random_input() for _ in range(100000)]
    start_time = time()
    for vector in vectors:
        Kasumi._f(vector[0], vector[1], vector[2], vector[3], vector[4])
    end_time = time()
    duration = end_time - start_time
    print(
        f"KASUMI round function performance: {duration:.6f} seconds for 100000 calls ({100000 / duration:.4f} calls/second)"
    )
