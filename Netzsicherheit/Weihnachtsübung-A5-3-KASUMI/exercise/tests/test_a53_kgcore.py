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


def _load_test_vectors() -> list[tuple[int, int, int, int, int, int, int, int]]:
    """
    Load A5/3 KGCORE test vectors from vectors/a53_kgcore.csv
    :return: List of test vectors as tuples (ca, cb, cc, cd, ce, ck, cl, expected)
    """
    vectors = []
    with open(f"{path.dirname(__file__)}/vectors/a53_kgcore.csv", "r") as f:
        next(f)
        for line in f:
            if line.startswith("#") or line.strip() == "":
                continue
            parts = line.strip().split(",")
            ca = int(parts[0], 16)
            cb = int(parts[1], 16)
            cc = int(parts[2], 16)
            cd = int(parts[3], 16)
            ce = int(parts[4], 16)
            ck = int(parts[5], 16)
            cl = int(parts[6], 16)
            expected = int(parts[7], 16)
            vectors.append((ca, cb, cc, cd, ce, ck, cl, expected))
    return vectors


def _generate_random_input() -> tuple[int, int, int, int, int, int, int]:
    """
    Generate a random test vector for A5/3 KGCORE
    :return: Tuple (ca, cb, cc, cd, ce, ck, cl)
    """
    ca = randint(0, 0xFF)
    cb = randint(0, 0x1F)
    cc = randint(0, 0xFFFFFFFF)
    cd = randint(0, 0x01)
    ce = randint(0, 0xFFFF)
    ck = randint(0, 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF)
    cl = randint(128, 2048)
    return ca, cb, cc, cd, ce, ck, cl


@pytest.mark.dependency()
def test_kgcore_interface() -> None:
    """
    Test that the A5/3 KGCORE function has the correct interface
    """
    sig = signature(A53._kgcore)
    assert (
        len(sig.parameters) == 7
    ), "KGCORE function does not have exactly 7 parameters"
    params = list(sig.parameters.values())
    assert params[0].name == "ca", "First parameter is not named 'ca'"
    assert params[0].annotation == int, "First parameter's annotation is not int"
    assert params[1].name == "cb", "Second parameter is not named 'cb'"
    assert params[1].annotation == int, "Second parameter's annotation is not int"
    assert params[2].name == "cc", "Third parameter is not named 'cc'"
    assert params[2].annotation == int, "Third parameter's annotation is not int"
    assert params[3].name == "cd", "Fourth parameter is not named 'cd'"
    assert params[3].annotation == int, "Fourth parameter's annotation is not int"
    assert params[4].name == "ce", "Fifth parameter is not named 'ce'"
    assert params[4].annotation == int, "Fifth parameter's annotation is not int"
    assert params[5].name == "ck", "Sixth parameter is not named 'ck'"
    assert params[5].annotation == int, "Sixth parameter's annotation is not int"
    assert params[6].name == "cl", "Seventh parameter is not named 'cl'"
    assert params[6].annotation == int, "Seventh parameter's annotation is not int"
    assert (
        sig.return_annotation == int
    ), "KGCORE function's return annotation is not int"


@pytest.mark.dependency(depends=["test_kgcore_interface"])
def test_kgcore_returns_int() -> None:
    """
    Test that the A5/3 KGCORE function returns an integer
    """
    ca, cb, cc, cd, ce, ck, cl = _generate_random_input()
    result = A53._kgcore(ca, cb, cc, cd, ce, ck, cl)
    assert isinstance(result, int), "KGCORE function did not return an integer"


@pytest.mark.dependency(depends=["test_kgcore_returns_int"])
def test_kgcore_output_bit_length() -> None:
    """
    Test that the A5/3 KGCORE function returns an integer with the correct bit length
    """
    ca, cb, cc, cd, ce, ck, cl = _generate_random_input()
    result = A53._kgcore(ca, cb, cc, cd, ce, ck, cl)
    assert (
        result.bit_length() <= cl
    ), "KGCORE function returned an integer with incorrect bit length"


def test_kgcore_does_not_raise(subtests) -> None:
    """
    Use 1000 random inputs to test that the A5/3 KGCORE function does not raise any exceptions.
    If the KASUMI implementation uses any stubs, reduce the number of iterations to 5 to avoid long test times.
    """
    iterations = 1000
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing iterations to 5 for testing"
        )
        iterations = 5
    for _ in range(iterations):
        ca, cb, cc, cd, ce, ck, cl = _generate_random_input()
        with subtests.test(
            ca="%02X" % ca,
            cb="%02X" % cb,
            cc="%08X" % cc,
            cd="%02X" % cd,
            ce="%04X" % ce,
            ck="%032X" % ck,
            cl=cl,
        ):
            try:
                A53._kgcore(ca, cb, cc, cd, ce, ck, cl)
            except Exception as e:
                pytest.fail(f"KGCORE function raised an exception: {e}")


@pytest.mark.dependency(depends=["test_kgcore_output_bit_length"])
def test_kgcore_correctness(subtests) -> None:
    """
    Test A5/3 KGCORE function against a set of test vectors.
    If the KASUMI implementation uses any stubs, reduce the number of test vectors to 5 to avoid long test times.
    """
    vectors = _load_test_vectors()
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing test vectors to first 5 for correctness testing"
        )
        vectors = vectors[:5]
    for vector in vectors:
        with subtests.test(
            ca="%02X" % vector[0],
            cb="%02X" % vector[1],
            cc="%08X" % vector[2],
            cd="%02X" % vector[3],
            ce="%04X" % vector[4],
            ck="%032X" % vector[5],
            cl=vector[6],
        ):
            actual = A53._kgcore(
                vector[0],
                vector[1],
                vector[2],
                vector[3],
                vector[4],
                vector[5],
                vector[6],
            )
            assert (
                "%X" % actual == "%X" % vector[7]
            ), "KGCORE output does not match expected value"


@pytest.mark.dependency(depends=["test_kgcore_correctness"])
def test_kgcore_performance() -> None:
    """
    Test A5/3 KGCORE function performance by measuring the time taken to perform 10000 KGCORE operations.
    If the KASUMI implementation uses any stubs, skip this test to avoid long test times.
    """
    if _uses_any_stub():
        pytest.skip(
            "KASUMI implementation used one or multiple stubs; skipping KGCORE performance test"
        )
    vectors = [_generate_random_input() for _ in range(10000)]
    start_time = time()
    for vector in vectors:
        A53._kgcore(
            vector[0],
            vector[1],
            vector[2],
            vector[3],
            vector[4],
            vector[5],
            228,
        )
    end_time = time()
    duration = end_time - start_time
    print(
        f"A5/3 KGCORE function performance: {duration:.6f} seconds for 10000 KGCORE operations ({10000 / duration:.4f} KGCORE operations/second)"
    )
