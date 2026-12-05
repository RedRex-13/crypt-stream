
import pytest

from fscryptography import Manager, key


def test_manager_encrypt_decrypt(tmp_path):
    secret_key = key.generate()
    manager = Manager(key=secret_key)

    original = tmp_path / "original.txt"
    encrypted = tmp_path / "encrypted.bin"
    recovered = tmp_path / "recovered.txt"

    content = b"Contenido secreto de prueba."
    original.write_bytes(content)

    manager.encrypt(original, encrypted)
    manager.decrypt(encrypted, recovered)

    assert encrypted.exists()
    assert recovered.read_bytes() == content


def test_manager_rejects_invalid_key_type():
    with pytest.raises(TypeError):
        Manager(key="not bytes")


def test_manager_rejects_invalid_key_length():
    with pytest.raises(ValueError):
        Manager(key=b"too short")


def test_manager_wrong_key_fails(tmp_path):
    original = tmp_path / "original.txt"
    encrypted = tmp_path / "encrypted.bin"
    recovered = tmp_path / "recovered.txt"

    original.write_bytes(b"Secret data")

    Manager(key=key.generate()).encrypt(original, encrypted)

    wrong_manager = Manager(key=key.generate())

    with pytest.raises(Exception):
        wrong_manager.decrypt(encrypted, recovered)
