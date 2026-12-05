
import pytest

from fscryptography import key

def test_generate_returns_32_bytes():
    secret_key = key.generate()

    assert isinstance(secret_key, bytes)
    assert len(secret_key) == 32


def test_generate_returns_different_keys():
    assert key.generate() != key.generate()


def test_encode_decode_roundtrip():
    secret_key = key.generate()

    encoded = key.encode(secret_key)
    decoded = key.decode(encoded)

    assert isinstance(encoded, str)
    assert decoded == secret_key


def test_encode_rejects_invalid_type():
    with pytest.raises(TypeError):
        key.encode("not bytes")


def test_encode_rejects_invalid_length():
    with pytest.raises(ValueError):
        key.encode(b"too short")


def test_decode_rejects_invalid_type():
    with pytest.raises(TypeError):
        key.decode(b"not a string")


def test_decode_rejects_invalid_base64():
    with pytest.raises(ValueError):
        key.decode("esto no es base64")


def test_decode_rejects_wrong_key_length():
    import base64

    encoded = base64.b64encode(b"short").decode("ascii")

    with pytest.raises(ValueError):
        key.decode(encoded)
