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
    Check if the KASUMI encrypt stub was used
    :return: True if the KASUMI encrypt stub was used, False otherwise
    """
    stub.reset_stub_called()
    instance = Kasumi(0x0.to_bytes(16, byteorder="big"))
    instance.decrypt(0x0.to_bytes(8, byteorder="big"))
    return stub.kasumi_decrypt_stub_called()


def _uses_any_stub() -> bool:
    """
    Check if any KASUMI stub was used
    :return: True if any KASUMI stub was used, False otherwise
    """
    stub.reset_stub_called()
    instance = Kasumi(0x0.to_bytes(16, byteorder="big"))
    instance.decrypt(0x0.to_bytes(8, byteorder="big"))
    return stub.any_stub_called()


def _load_test_vectors() -> list[tuple[int, int, int]]:
    """
    Load KASUMI decryption test vectors from vectors/kasumi_decrypt.csv
    :return: List of test vectors as tuples (K, ct, expected)
    """
    vectors = []
    with open(f"{path.dirname(__file__)}/vectors/kasumi_decrypt.csv", "r") as f:
        next(f)
        for line in f:
            if line.startswith("#") or line.strip() == "":
                continue
            parts = line.strip().split(",")
            K = int(parts[0], 16)
            ct = int(parts[1], 16)
            expected = int(parts[2], 16)
            vectors.append((K, ct, expected))
    return vectors


def _generate_random_input() -> tuple[int, int]:
    """
    Generate a random test vector for KASUMI decryption
    :return: Tuple (K, ct)
    """
    K = randint(0, 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF)
    ct = randint(0, 0xFFFFFFFFFFFFFFFF)
    return K, ct


@pytest.mark.dependency()
def test_decrypt_stub_not_called() -> None:
    """
    Test that the KASUMI decrypt stub is not called when the decrypt function is invoked
    """
    assert not _uses_stub(), "decrypt function uses stub implementation"


@pytest.mark.dependency()
def test_decrypt_interface() -> None:
    """
    Test that the KASUMI decrypt function has the correct interface
    """
    sig = signature(Kasumi.decrypt)
    assert (
        len(sig.parameters) == 2
    ), "decrypt function does not have exactly two parameters, including self"
    params = list(sig.parameters.values())
    assert (
        params[0].name == "self"
    ), "First parameter of decrypt function is not named 'self'"
    assert (
        params[1].name == "ct"
    ), "Second parameter of decrypt function is not named 'ct'"
    assert (
        params[1].annotation == bytes
    ), "Second parameter of decrypt function is not annotated as bytes"
    assert (
        sig.return_annotation == bytes
    ), "decrypt function does not have return annotation bytes"


@pytest.mark.dependency()
def test_decrypt_internal_interface() -> None:
    """
    Test that the KASUMI internal _decrypt function has the correct interface
    """
    sig = signature(Kasumi._decrypt)
    assert (
        len(sig.parameters) == 2
    ), "_decrypt function does not have exactly two parameters, including self"
    params = list(sig.parameters.values())
    assert (
        params[0].name == "self"
    ), "First parameter of _decrypt function is not named 'self'"
    assert (
        params[1].name == "ct"
    ), "Second parameter of _decrypt function is not named 'ct'"
    assert (
        params[1].annotation == int
    ), "Second parameter of _decrypt function is not annotated as int"
    assert (
        sig.return_annotation == int
    ), "_decrypt function does not have return annotation int"


@pytest.mark.dependency(depends=["test_decrypt_interface"])
def test_decrypt_returns_bytes() -> None:
    """
    Test that the KASUMI decrypt function returns bytes
    """
    K, ct = _generate_random_input()
    instance = Kasumi(K.to_bytes(16, byteorder="big"))
    result = instance.decrypt(ct.to_bytes(8, byteorder="big"))
    assert isinstance(result, bytes), "decrypt function did not return bytes"


@pytest.mark.dependency(depends=["test_decrypt_internal_interface"])
def test_decrypt_internal_returns_int() -> None:
    """
    Test that the KASUMI internal _decrypt function returns an integer
    """
    K, ct = _generate_random_input()
    instance = Kasumi(K.to_bytes(16, byteorder="big"))
    result = instance._decrypt(ct)
    assert isinstance(result, int), "_decrypt function did not return int"


@pytest.mark.dependency(
    depends=["test_decrypt_stub_not_called", "test_decrypt_returns_bytes"]
)
def test_decrypt_output_bit_length() -> None:
    """
    Test that the KASUMI decrypt function output has a bit length of 64
    """
    K, ct = _generate_random_input()
    instance = Kasumi(K.to_bytes(16, byteorder="big"))
    result = instance.decrypt(ct.to_bytes(8, byteorder="big"))
    result_int = int.from_bytes(result, byteorder="big")
    assert (
        result_int.bit_length() <= 64
    ), "decrypt function output does not have a bit length of 64 or less"


@pytest.mark.dependency(
    depends=["test_decrypt_stub_not_called", "test_decrypt_internal_returns_int"]
)
def test_decrypt_internal_output_bit_length() -> None:
    """
    Test that the KASUMI internal _decrypt function output has a bit length of 64
    """
    K, ct = _generate_random_input()
    instance = Kasumi(K.to_bytes(16, byteorder="big"))
    result = instance._decrypt(ct)
    assert (
        result.bit_length() <= 64
    ), "_decrypt function output does not have a bit length of 64 or less"


@pytest.mark.dependency(depends=["test_decrypt_stub_not_called"])
def test_decrypt_does_not_raise(subtests) -> None:
    """
    Use 1000 random keys (reduced to 5 if stubs are used) and ciphertexts to test that the KASUMI decrypt function does not raise any exceptions
    """
    iterations = 1000
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing iterations to 5 for testing"
        )
        iterations = 5
    for _ in range(iterations):
        K, ct = _generate_random_input()
        with subtests.test(K="%032X" % K, ct="%016X" % ct):
            try:
                instance = Kasumi(K.to_bytes(16, byteorder="big"))
                instance.decrypt(ct.to_bytes(8, byteorder="big"))
            except Exception as e:
                pytest.fail(f"Decrypt function raised an exception: {e}")


@pytest.mark.dependency(depends=["test_decrypt_stub_not_called"])
def test_decrypt_internal_does_not_raise(subtests) -> None:
    """
    Use 1000 random keys (reduced to 5 if stubs are used) and ciphertexts to test that the KASUMI internal _decrypt function does not raise any exceptions
    """
    iterations = 1000
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing iterations to 5 for testing"
        )
        iterations = 5
    for _ in range(iterations):
        K, ct = _generate_random_input()
        with subtests.test(K="%032X" % K, ct="%016X" % ct):
            try:
                instance = Kasumi(K.to_bytes(16, byteorder="big"))
                instance._decrypt(ct)
            except Exception as e:
                pytest.fail(f"Internal decrypt function raised an exception: {e}")


@pytest.mark.dependency(
    depends=["test_decrypt_stub_not_called", "test_decrypt_output_bit_length"]
)
def test_decrypt_correctness(subtests) -> None:
    """
    Test KASUMI decrypt function against a set of test vectors. Only the first five vectors are tested if stubs are in use.
    """
    vectors = _load_test_vectors()
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing test vectors to first 5 for correctness testing"
        )
        vectors = vectors[:5]
    for vector in vectors:
        with subtests.test(K="%032X" % vector[0], ct="%016X" % vector[1]):
            instance = Kasumi(vector[0].to_bytes(16, byteorder="big"))
            actual = instance.decrypt(vector[1].to_bytes(8, byteorder="big"))
            actual_int = int.from_bytes(actual, byteorder="big")
            assert (
                "%016X" % actual_int == "%016X" % vector[2]
            ), "Plaintext does not match expected value"


@pytest.mark.dependency(
    depends=["test_decrypt_stub_not_called", "test_decrypt_internal_output_bit_length"]
)
def test_decrypt_internal_correctness(subtests) -> None:
    """
    Test KASUMI internal _decrypt function against a set of test vectors. Only the first five vectors are tested if stubs are in use.
    """
    vectors = _load_test_vectors()
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing test vectors to first 5 for correctness testing"
        )
        vectors = vectors[:5]
    for vector in vectors:
        with subtests.test(K="%032X" % vector[0], ct="%016X" % vector[1]):
            instance = Kasumi(vector[0].to_bytes(16, byteorder="big"))
            actual = instance._decrypt(vector[1])
            assert (
                "%016X" % actual == "%016X" % vector[2]
            ), "Plaintext does not match expected value"


@pytest.mark.dependency(
    depends=["test_decrypt_stub_not_called", "test_decrypt_internal_output_bit_length"]
)
def test_encrypt_decrypt_is_identity(subtests) -> None:
    """
    Test that decrypting an encrypted plaintext returns the original plaintext. Only the first five vectors are tested if stubs are in use.
    """
    vectors = _load_test_vectors()
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing test vectors to first 5 for identity testing"
        )
        vectors = vectors[:5]
    for vector in vectors:
        with subtests.test(K="%032X" % vector[0], pt="%016X" % vector[2]):
            instance = Kasumi(vector[0].to_bytes(16, byteorder="big"))
            ct = instance.encrypt(vector[2].to_bytes(8, byteorder="big"))
            decrypted = instance.decrypt(ct)
            assert (
                "%016X" % int.from_bytes(decrypted, byteorder="big")
                == "%016X" % vector[2]
            ), "Decrypted ciphertext does not match original plaintext"


@pytest.mark.dependency(
    depends=["test_decrypt_correctness", "test_encrypt_decrypt_is_identity"]
)
def test_decrypt_performance() -> None:
    """
    Test KASUMI decrypt function performance by measuring the time taken to perform 100000 decryptions
    """
    if _uses_any_stub():
        pytest.skip("Some KASUMI stubs are used, skipping performance test")
    vectors = [_generate_random_input() for _ in range(100000)]
    # Just use the first key for all decryptions to avoid measuring key schedule time
    instance = Kasumi(vectors[0][0].to_bytes(16, byteorder="big"))
    start_time = time()
    for vector in vectors:
        instance.decrypt(vector[1].to_bytes(8, byteorder="big"))
    end_time = time()
    duration = end_time - start_time
    print(
        f"KASUMI decrypt function performance: {duration:.6f} seconds for 100000 decryptions ({100000 / duration:.4f} decryptions/second)"
    )
