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
    Check if the KASUMI FL stub was used
    :return: True if the KASUMI FL stub was used, False otherwise
    """
    stub.reset_stub_called()
    Kasumi._FL(0x00000000, (0x0000, 0x0000))
    return stub.kasumi_fl_stub_called()


def _load_test_vectors() -> list[tuple[int, tuple[int, int], int]]:
    """
    Load KASUMI FL test vectors from vectors/kasumi_fl.csv
    :return: List of test vectors as tuples (I, KLi, expected)
    """
    vectors = []
    with open(f"{path.dirname(__file__)}/vectors/kasumi_fl.csv", "r") as f:
        next(f)
        for line in f:
            if line.startswith("#") or line.strip() == "":
                continue
            parts = line.strip().split(",")
            I = int(parts[0], 16)
            KLi = (int(parts[1], 16), int(parts[2], 16))
            expected = int(parts[3], 16)
            vectors.append((I, KLi, expected))
    return vectors


def _generate_random_input() -> tuple[int, tuple[int, int]]:
    """
    Generate a random test vector for KASUMI FL function
    :return: Tuple (I, KLi)
    """
    I = randint(0, 0xFFFFFFFF)
    KLi = (randint(0, 0xFFFF), randint(0, 0xFFFF))
    return I, KLi


@pytest.mark.dependency()
def test_fl_stub_not_called() -> None:
    """
    Test that the KASUMI FL stub is not called when the FL function is invoked
    """
    assert not _uses_stub(), "FL function uses stub implementation"


@pytest.mark.dependency()
def test_fl_interface() -> None:
    """
    Test that the KASUMI FL function has the correct interface
    """
    sig = signature(Kasumi._FL)
    assert len(sig.parameters) == 2, "FL function does not have exactly two parameters"
    params = list(sig.parameters.values())
    assert params[0].name == "I", "First parameter of FL function is not named 'I'"
    assert (
        params[0].annotation == int
    ), "First parameter of FL function is not annotated as int"
    assert params[1].name == "KLi", "Second parameter of FL function is not named 'KLi'"
    assert (
        params[1].annotation == tuple[int, int]
    ), "Second parameter of FL function is not annotated as tuple[int, int]"
    assert (
        sig.return_annotation == int
    ), "FL function does not have return annotation int"


@pytest.mark.dependency(depends=["test_fl_interface"])
def test_fl_returns_int() -> None:
    """
    Test that the KASUMI FL function returns an integer
    """
    I, KLi = _generate_random_input()
    result = Kasumi._FL(I, KLi)
    assert isinstance(result, int), "FL function did not return an integer"


@pytest.mark.dependency(depends=["test_fl_stub_not_called", "test_fl_returns_int"])
def test_fl_output_bit_length() -> None:
    """
    Test that the KASUMI FL function returns a 32-bit integer
    """
    I, KLi = _generate_random_input()
    result = Kasumi._FL(I, KLi)
    assert result.bit_length() <= 32, "FL function did not return a 32-bit integer"


@pytest.mark.dependency(depends=["test_fl_stub_not_called"])
def test_fl_does_not_raise(subtests: pytest.Subtests) -> None:
    """
    Use 1000 random inputs to test that the KASUMI FL function does not raise any exceptions
    """
    for _ in range(1000):
        I, KLi = _generate_random_input()
        with subtests.test(I="%08X" % I, KLi="(%04X, %04X)" % KLi):
            try:
                Kasumi._FL(I, KLi)
            except Exception as e:
                pytest.fail(f"FL function raised an exception: {e}")


@pytest.mark.dependency(
    depends=["test_fl_stub_not_called", "test_fl_output_bit_length"]
)
def test_fl_correctness(subtests: pytest.Subtests) -> None:
    """
    Test KASUMI FL function against a set of test vectors
    """
    vectors = _load_test_vectors()
    for vector in vectors:
        with subtests.test(I="%08X" % vector[0], KLi="(%04X, %04X)" % vector[1]):
            actual = Kasumi._FL(vector[0], vector[1])
            assert (
                "%08X" % actual == "%08X" % vector[2]
            ), "FL output does not match expected value"


@pytest.mark.dependency(depends=["test_fl_correctness"])
def test_fl_performance() -> None:
    """
    Test KASUMI FL function performance by measuring the time taken to perform 100000 calls
    """
    vectors = [_generate_random_input() for _ in range(100000)]
    start_time = time()
    for vector in vectors:
        Kasumi._FL(vector[0], vector[1])
    end_time = time()
    duration = end_time - start_time
    print(
        f"KASUMI FL function performance: {duration:.6f} seconds for 100000 calls ({100000 / duration:.4f} calls/second)"
    )
