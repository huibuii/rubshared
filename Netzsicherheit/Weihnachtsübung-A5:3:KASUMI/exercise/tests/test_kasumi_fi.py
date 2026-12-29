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
    Check if the KASUMI FI stub was used
    :return: True if the KASUMI FI stub was used, False otherwise
    """
    stub.reset_stub_called()
    Kasumi._FI(0x0000, 0x0000)
    return stub.kasumi_fi_stub_called()


def _load_test_vectors() -> list[tuple[int, int, int]]:
    """
    Load KASUMI FI test vectors from vectors/kasumi_fi.csv
    :return: List of test vectors as tuples (I, KIij, expected)
    """
    vectors = []
    with open(f"{path.dirname(__file__)}/vectors/kasumi_fi.csv", "r") as f:
        next(f)
        for line in f:
            if line.startswith("#") or line.strip() == "":
                continue
            parts = line.strip().split(",")
            I = int(parts[0], 16)
            KIij = int(parts[1], 16)
            expected = int(parts[2], 16)
            vectors.append((I, KIij, expected))
    return vectors


def _generate_random_input() -> tuple[int, int]:
    """
    Generate a random test vector for KASUMI FI function
    :return: Tuple (I, KIij)
    """
    I = randint(0, 0xFFFF)
    KIij = randint(0, 0xFFFF)
    return I, KIij


@pytest.mark.dependency()
def test_fi_stub_not_called() -> None:
    """
    Test that the KASUMI FI stub is not called when the FI function is invoked
    """
    assert not _uses_stub(), "FI function uses stub implementation"


@pytest.mark.dependency()
def test_fi_interface() -> None:
    """
    Test that the KASUMI FI function has the correct interface
    """
    sig = signature(Kasumi._FI)
    assert len(sig.parameters) == 2, "FI function does not have exactly two parameters"
    params = list(sig.parameters.values())
    assert params[0].name == "I", "First parameter of FI function is not named 'I'"
    assert (
        params[0].annotation == int
    ), "First parameter of FI function is not annotated as int"
    assert (
        params[1].name == "KIij"
    ), "Second parameter of FI function is not named 'KIij'"
    assert (
        params[1].annotation == int
    ), "Second parameter of FI function is not annotated as int"
    assert (
        sig.return_annotation == int
    ), "FI function does not have return annotation int"


@pytest.mark.dependency(depends=["test_fi_interface"])
def test_fi_returns_int() -> None:
    """
    Test that the KASUMI FI function returns an integer
    """
    I, KIij = _generate_random_input()
    result = Kasumi._FI(I, KIij)
    assert isinstance(result, int), "FI function did not return an integer"


@pytest.mark.dependency(depends=["test_fi_stub_not_called", "test_fi_returns_int"])
def test_fi_output_bit_length() -> None:
    """
    Test that the KASUMI FI function returns a 16-bit integer
    """
    I, KIij = _generate_random_input()
    result = Kasumi._FI(I, KIij)
    assert (
        result.bit_length() <= 16
    ), "FI function returned an integer larger than 16 bits"


@pytest.mark.dependency(depends=["test_fi_stub_not_called"])
def test_fi_does_not_raise(subtests: pytest.Subtests) -> None:
    """
    Use 1000 random inputs to test that the KASUMI FI function does not raise any exceptions
    """
    for _ in range(1000):
        I, KIij = _generate_random_input()
        with subtests.test(I="%04X" % I, KIij="%04X" % KIij):
            try:
                Kasumi._FI(I, KIij)
            except Exception as e:
                pytest.fail(f"FI function raised an exception: {e}")


@pytest.mark.dependency(
    depends=["test_fi_stub_not_called", "test_fi_output_bit_length"]
)
def test_fi_correctness(subtests: pytest.Subtests) -> None:
    """
    Test KASUMI FI function against a set of test vectors
    """
    vectors = _load_test_vectors()
    for vector in vectors:
        with subtests.test(I="%04X" % vector[0], KIij="%04X" % vector[1]):
            actual = Kasumi._FI(vector[0], vector[1])
            assert (
                "%04X" % actual == "%04X" % vector[2]
            ), "FI output does not match expected value"


@pytest.mark.dependency(depends=["test_fi_correctness"])
def test_fi_performance() -> None:
    """
    Test KASUMI FI function performance by measuring the time taken to perform 100000 calls
    """
    vectors = [_generate_random_input() for _ in range(100000)]
    start_time = time()
    for vector in vectors:
        Kasumi._FI(vector[0], vector[1])
    end_time = time()
    duration = end_time - start_time
    print(
        f"KASUMI FI function performance: {duration:.6f} seconds for 100000 calls ({100000 / duration:.4f} calls/second)"
    )
