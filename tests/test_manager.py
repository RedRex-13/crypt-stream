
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


def test_manager_accepts_base64_key():
    secret_key = key.generate()
    encoded_key = key.encode(secret_key)

    manager = Manager(key=encoded_key)

    assert manager._key == bytearray(secret_key)


def test_manager_rejects_invalid_base64_key():
    with pytest.raises(ValueError):
        Manager(key="esto no es una clave base64 válida")


def test_manager_rejects_invalid_key_type():
    with pytest.raises(TypeError):
        Manager(key=12345)

def test_manager_base64_encrypt_decrypt(tmp_path):
    secret_key = key.generate()
    encoded_key = key.encode(secret_key)
    manager = Manager(key=encoded_key)

    original = tmp_path / "original.txt"
    encrypted = tmp_path / "encrypted.bin"
    recovered = tmp_path / "recovered.txt"

    content = b"Prueba con clave codificada en Base64"
    original.write_bytes(content)

    manager.encrypt(original, encrypted)
    manager.decrypt(encrypted, recovered)

    assert recovered.read_bytes() == content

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

def test_file_manager_encrypt_decrypt(tmp_path):
    secret_key = key.generate()
    manager = Manager(key=secret_key)

    original = tmp_path / "documento.txt"
    original.write_bytes(b"Prueba de la nueva API")

    encrypted = manager.file.encrypt(original)

    assert encrypted == tmp_path / "documento.txt.enc"
    assert encrypted.exists()

    # Retirar el original para que el destino esté libre.
    original.unlink()

    # Descifrar recuperando el archivo original.
    decrypted = manager.file.decrypt(encrypted)

    assert decrypted == original
    assert decrypted.read_bytes() == b"Prueba de la nueva API"


def test_manager_close_invalidates_key():
    manager = Manager(key=key.generate())

    manager.close()

    assert manager._closed is True
    assert all(value == 0 for value in manager._key)


def test_manager_close_is_idempotent():
    manager = Manager(key=key.generate())

    manager.close()
    manager.close()

    assert manager._closed is True


def test_manager_cannot_encrypt_after_close(tmp_path):
    manager = Manager(key=key.generate())
    manager.close()

    original = tmp_path / "documento.txt"
    original.write_bytes(b"Contenido de prueba")

    with pytest.raises(RuntimeError, match="cerrado"):
        manager.file.encrypt(original)


def test_manager_cannot_decrypt_after_close(tmp_path):
    manager = Manager(key=key.generate())

    encrypted = tmp_path / "documento.txt.enc"
    encrypted.write_bytes(b"Contenido de prueba")

    manager.close()

    with pytest.raises(RuntimeError, match="cerrado"):
        manager.file.decrypt(encrypted)
