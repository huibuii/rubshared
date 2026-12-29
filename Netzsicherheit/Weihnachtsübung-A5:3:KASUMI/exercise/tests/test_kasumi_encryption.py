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
    instance.encrypt(0x0.to_bytes(8, byteorder="big"))
    return stub.kasumi_encrypt_stub_called()


def _uses_any_stub() -> bool:
    """
    Check if any KASUMI stub was used
    :return: True if any KASUMI stub was used, False otherwise
    """
    stub.reset_stub_called()
    instance = Kasumi(0x0.to_bytes(16, byteorder="big"))
    instance.encrypt(0x0.to_bytes(8, byteorder="big"))
    return stub.any_stub_called()


def _load_test_vectors() -> list[tuple[int, int, int]]:
    """
    Load KASUMI encryption test vectors from vectors/kasumi_encrypt.csv
    :return: List of test vectors as tuples (K, pt, expected)
    """
    vectors = []
    with open(f"{path.dirname(__file__)}/vectors/kasumi_encrypt.csv", "r") as f:
        next(f)
        for line in f:
            if line.startswith("#") or line.strip() == "":
                continue
            parts = line.strip().split(",")
            K = int(parts[0], 16)
            pt = int(parts[1], 16)
            expected = int(parts[2], 16)
            vectors.append((K, pt, expected))
    return vectors


def _generate_random_input() -> tuple[int, int]:
    """
    Generate a random test vector for KASUMI encryption
    :return: Tuple (K, pt)
    """
    K = randint(0, 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF)
    pt = randint(0, 0xFFFFFFFFFFFFFFFF)
    return K, pt


@pytest.mark.dependency()
def test_encrypt_stub_not_called() -> None:
    """
    Test that the KASUMI encrypt stub is not called when the encrypt function is invoked
    """
    assert not _uses_stub(), "encrypt function uses stub implementation"


@pytest.mark.dependency()
def test_encrypt_interface() -> None:
    """
    Test that the KASUMI encrypt function has the correct interface
    """
    sig = signature(Kasumi.encrypt)
    assert (
        len(sig.parameters) == 2
    ), "encrypt function does not have exactly two parameters, including self"
    params = list(sig.parameters.values())
    assert (
        params[0].name == "self"
    ), "First parameter of encrypt function is not named 'self'"
    assert (
        params[1].name == "pt"
    ), "Second parameter of encrypt function is not named 'pt'"
    assert (
        params[1].annotation == bytes
    ), "Second parameter of encrypt function is not annotated as bytes"
    assert (
        sig.return_annotation == bytes
    ), "encrypt function does not have return annotation bytes"


@pytest.mark.dependency()
def test_encrypt_internal_interface() -> None:
    """
    Test that the KASUMI internal _encrypt function has the correct interface
    """
    sig = signature(Kasumi._encrypt)
    assert (
        len(sig.parameters) == 2
    ), "_encrypt function does not have exactly two parameters, including self"
    params = list(sig.parameters.values())
    assert (
        params[0].name == "self"
    ), "First parameter of _encrypt function is not named 'self'"
    assert (
        params[1].name == "pt"
    ), "Second parameter of _encrypt function is not named 'pt'"
    assert (
        params[1].annotation == int
    ), "Second parameter of _encrypt function is not annotated as int"
    assert (
        sig.return_annotation == int
    ), "_encrypt function does not have return annotation int"


@pytest.mark.dependency(depends=["test_encrypt_interface"])
def test_encrypt_returns_bytes() -> None:
    """
    Test that the KASUMI encrypt function returns bytes
    """
    K, pt = _generate_random_input()
    instance = Kasumi(K.to_bytes(16, byteorder="big"))
    result = instance.encrypt(pt.to_bytes(8, byteorder="big"))
    assert isinstance(result, bytes), "encrypt function did not return bytes"


@pytest.mark.dependency(depends=["test_encrypt_internal_interface"])
def test_encrypt_internal_returns_int() -> None:
    """
    Test that the KASUMI internal _encrypt function returns an integer
    """
    K, pt = _generate_random_input()
    instance = Kasumi(K.to_bytes(16, byteorder="big"))
    result = instance._encrypt(pt)
    assert isinstance(result, int), "_encrypt function did not return an integer"


@pytest.mark.dependency(
    depends=["test_encrypt_stub_not_called", "test_encrypt_returns_bytes"]
)
def test_encrypt_output_bit_length() -> None:
    """
    Test that the KASUMI encrypt function returns an 8-byte ciphertext
    """
    K, pt = _generate_random_input()
    instance = Kasumi(K.to_bytes(16, byteorder="big"))
    result = instance.encrypt(pt.to_bytes(8, byteorder="big"))
    result_int = int.from_bytes(result, byteorder="big")
    assert (
        result_int.bit_length() <= 64
    ), "encrypt function returned a ciphertext larger than 64 bits"


@pytest.mark.dependency(
    depends=["test_encrypt_stub_not_called", "test_encrypt_internal_returns_int"]
)
def test_encrypt_internal_output_bit_length() -> None:
    """
    Test that the KASUMI internal _encrypt function returns a 64-bit ciphertext
    """
    K, pt = _generate_random_input()
    instance = Kasumi(K.to_bytes(16, byteorder="big"))
    result = instance._encrypt(pt)
    assert (
        result.bit_length() <= 64
    ), "_encrypt function returned a ciphertext larger than 64 bits"


@pytest.mark.dependency(depends=["test_encrypt_stub_not_called"])
def test_encrypt_does_not_raise(subtests) -> None:
    """
    Use 1000 random keys (reduced to 5 when stubs are used) and plaintexts to test that the KASUMI encrypt function does not raise any exceptions
    """
    iterations = 1000
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing iterations to 5 for testing"
        )
        iterations = 5
    for _ in range(iterations):
        K, pt = _generate_random_input()
        with subtests.test(K="%032X" % K, pt="%016X" % pt):
            try:
                instance = Kasumi(K.to_bytes(16, byteorder="big"))
                instance.encrypt(pt.to_bytes(8, byteorder="big"))
            except Exception as e:
                pytest.fail(f"Encrypt function raised an exception: {e}")


@pytest.mark.dependency(depends=["test_encrypt_stub_not_called"])
def test_encrypt_internal_does_not_raise(subtests) -> None:
    """
    Use 1000 random keys (reduced to 5 when stubs are used) and plaintexts to test that the KASUMI internal _encrypt function does not raise any exceptions
    """
    iterations = 1000
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing iterations to 5 for testing"
        )
        iterations = 5
    for _ in range(iterations):
        K, pt = _generate_random_input()
        with subtests.test(K="%032X" % K, pt="%016X" % pt):
            try:
                instance = Kasumi(K.to_bytes(16, byteorder="big"))
                instance._encrypt(pt)
            except Exception as e:
                pytest.fail(f"Internal encrypt function raised an exception: {e}")


@pytest.mark.dependency(
    depends=["test_encrypt_stub_not_called", "test_encrypt_output_bit_length"]
)
def test_encrypt_correctness(subtests) -> None:
    """
    Test KASUMI encrypt function against a set of test vectors. Only the first five vectors are tested if stubs are in use.
    """
    vectors = _load_test_vectors()
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing test vectors to first 5 for correctness testing"
        )
        vectors = vectors[:5]
    for vector in vectors:
        with subtests.test(K="%032X" % vector[0], pt="%016X" % vector[1]):
            instance = Kasumi(vector[0].to_bytes(16, byteorder="big"))
            actual = instance.encrypt(vector[1].to_bytes(8, byteorder="big"))
            actual_int = int.from_bytes(actual, byteorder="big")
            assert (
                "%016X" % actual_int == "%016X" % vector[2]
            ), "Ciphertext does not match expected value"


@pytest.mark.dependency(
    depends=["test_encrypt_stub_not_called", "test_encrypt_internal_output_bit_length"]
)
def test_encrypt_internal_correctness(subtests) -> None:
    """
    Test KASUMI internal _encrypt function against a set of test vectors
    """
    vectors = _load_test_vectors()
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing test vectors to first 5 for correctness testing"
        )
        vectors = vectors[:5]
    for vector in vectors:
        with subtests.test(K="%032X" % vector[0], pt="%016X" % vector[1]):
            instance = Kasumi(vector[0].to_bytes(16, byteorder="big"))
            actual = instance._encrypt(vector[1])
            assert (
                "%016X" % actual == "%016X" % vector[2]
            ), "Ciphertext does not match expected value"


@pytest.mark.dependency(
    depends=["test_encrypt_stub_not_called", "test_encrypt_internal_output_bit_length"]
)
def test_decrypt_encrypt_is_identity(subtests) -> None:
    """
    Test that encrypting a decrypted plaintext returns the original ciphertext. Only the first five vectors are tested if stubs are in use.
    """
    vectors = _load_test_vectors()
    if _uses_any_stub():
        print(
            "Warning: Some KASUMI stubs are used, reducing test vectors to first 5 for correctness testing"
        )
        vectors = vectors[:5]
    for vector in vectors:
        with subtests.test(K="%032X" % vector[0], ct="%016X" % vector[2]):
            instance = Kasumi(vector[0].to_bytes(16, byteorder="big"))
            pt = instance.decrypt(vector[2].to_bytes(8, byteorder="big"))
            encrypted = instance.encrypt(pt)
            assert (
                "%016X" % int.from_bytes(encrypted, byteorder="big")
                == "%016X" % vector[2]
            ), "Re-encrypted ciphertext does not match original ciphertext"


@pytest.mark.dependency(
    depends=["test_encrypt_correctness", "test_decrypt_encrypt_is_identity"]
)
def test_encrypt_performance() -> None:
    """
    Test KASUMI encrypt function performance by measuring the time taken to perform 100000 encryptions
    """
    if _uses_any_stub():
        pytest.skip("Some KASUMI stubs are used, skipping performance test")
    vectors = [_generate_random_input() for _ in range(100000)]
    # Just use the first key for all encryptions to avoid measuring key schedule time
    instance = Kasumi(vectors[0][0].to_bytes(16, byteorder="big"))
    start_time = time()
    for vector in vectors:
        instance.encrypt(vector[1].to_bytes(8, byteorder="big"))
    end_time = time()
    duration = end_time - start_time
    print(
        f"KASUMI encrypt function performance: {duration:.6f} seconds for 100000 encryptions ({100000 / duration:.4f} encryptions/second)"
    )
