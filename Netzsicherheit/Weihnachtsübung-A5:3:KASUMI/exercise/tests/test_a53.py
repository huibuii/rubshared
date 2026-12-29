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
from ..a53 import A53


def _uses_any_stub() -> bool:
    """
    Check if the KASUMI encryption uses any stub
    :return: True if any KASUMI stub was used, False otherwise
    """
    stub.reset_stub_called()
    instance = Kasumi(0x0.to_bytes(16, byteorder="big"))
    instance.encrypt(0x0.to_bytes(8, byteorder="big"))
    return stub.any_stub_called()


def _load_test_vectors() -> list[tuple[int, int, int, int]]:
    """
    Load A5/3 test vectors from vectors/a53.csv
    :return: List of test vectors as tuples (Kc, count, expected_block1, expected_block2)
    """
    vectors = []
    with open(f"{path.dirname(__file__)}/vectors/a53.csv", "r") as f:
        next(f)
        for line in f:
            if line.startswith("#") or line.strip() == "":
                continue
            parts = line.strip().split(",")
            Kc = int(parts[0], 16)
            count = int(parts[1], 16)
            expected_block1 = int(parts[2], 16)
            expected_block2 = int(parts[3], 16)
            vectors.append((Kc, count, expected_block1, expected_block2))
    return vectors


def _generate_random_input() -> tuple[int, int]:
    """
    Generate a random test vector for A5/3 keystream generation
    :return: Tuple (Kc, count)
    """
    Kc = randint(0, 0xFFFFFFFFFFFFFFFF)
    count = randint(0, 0x3FFFFF)
    return Kc, count


@pytest.mark.dependency()
def test_keystream_interface() -> None:
    """
    Test that the A5/3 keystream function has the correct interface
    """
    sig = signature(A53.keystream)
    assert (
        len(sig.parameters) == 2
    ), "Keystream function does not have exactly two parameters, including self"
    params = list(sig.parameters.values())
    assert (
        params[0].name == "self"
    ), "First parameter of keystream function is not 'self'"
    assert (
        params[1].name == "count"
    ), "Second parameter of keystream function is not named 'count'"
    assert params[1].annotation == int, "Parameter 'count' is not annotated as int"
    assert (
        sig.return_annotation == tuple[int, int]
    ), "Keystream function does not have return annotation of tuple[int, int]"


@pytest.mark.dependency(depends=["test_keystream_interface"])
def test_keystream_returns_tuple() -> None:
    """
    Test that the A5/3 keystream function returns a tuple of two integers
    """
    Kc, count = _generate_random_input()
    instance = A53(Kc.to_bytes(8, byteorder="big"))
    result = instance.keystream(count)
    assert isinstance(result, tuple), "Keystream function did not return a tuple"
    assert len(result) == 2, "Keystream function did not return a tuple of length 2"
    assert isinstance(
        result[0], int
    ), "First element of keystream result is not an integer"
    assert isinstance(
        result[1], int
    ), "Second element of keystream result is not an integer"


@pytest.mark.dependency(depends=["test_keystream_returns_tuple"])
def test_keystream_output_bit_length() -> None:
    """
    Test that the A5/3 keystream function returns two integers each of 228 bits
    """
    Kc, count = _generate_random_input()
    instance = A53(Kc.to_bytes(8, byteorder="big"))
    block1, block2 = instance.keystream(count)
    assert block1.bit_length() <= 228, "First keystream block exceeds 228 bits"
    assert block2.bit_length() <= 228, "Second keystream block exceeds 228 bits"


def test_keystream_does_not_raise(subtests) -> None:
    """
    Use 1000 random keys and counters to test that the A5/3 keystream function does not raise any exceptions.
    If the KASUMI implementation uses any stubs, reduce the number of iterations to 5 to avoid long test times.
    """
    iterations = 1000
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing iterations to 5 for testing"
        )
        iterations = 5
    for _ in range(iterations):
        Kc, count = _generate_random_input()
        with subtests.test(Kc="%016X" % Kc, count="%08X" % count):
            try:
                instance = A53(Kc.to_bytes(8, byteorder="big"))
                instance.keystream(count)
            except Exception as e:
                pytest.fail(f"Keystream function raised an exception: {e}")


@pytest.mark.dependency(depends=["test_keystream_output_bit_length"])
def test_keystream_correctness(subtests) -> None:
    """
    Test A5/3 keystream function against a set of test vectors.
    If the KASUMI implementation uses any stubs, reduce the number of test vectors to 5 to avoid long test times.
    """
    vectors = _load_test_vectors()
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing test vectors to first 5 for correctness testing"
        )
        vectors = vectors[:5]
    for vector in vectors:
        with subtests.test(Kc="%016X" % vector[0], ctr="%08X" % vector[1]):
            instance = A53(vector[0].to_bytes(8, byteorder="big"))
            actual_block1, actual_block2 = instance.keystream(vector[1])
            assert (
                "%X" % actual_block1 == "%X" % vector[2]
            ), "First keystream block does not match expected value"
            assert (
                "%X" % actual_block2 == "%X" % vector[3]
            ), "Second keystream block does not match expected value"


@pytest.mark.dependency(depends=["test_keystream_correctness"])
def test_keystream_performance() -> None:
    """
    Test A5/3 keystream function performance by measuring the time taken to perform 10000 keystream generations
    """
    if _uses_any_stub():
        pytest.skip(
            "KASUMI implementation used one or multiple stubs; skipping keystream performance test"
        )
    vectors = [_generate_random_input() for _ in range(10000)]
    # Just use the first key for all keystream generations to avoid measuring key schedule time
    instance = A53(vectors[0][0].to_bytes(8, byteorder="big"))
    start_time = time()
    for vector in vectors:
        instance.keystream(vector[1])
    end_time = time()
    duration = end_time - start_time
    print(
        f"A5/3 keystream function performance: {duration:.6f} seconds for 10000 keystream generations ({10000 / duration:.4f} keystream generations/second)"
    )
