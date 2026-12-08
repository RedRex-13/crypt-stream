import pytest

from crypt_stream import Manager, key
from crypt_stream.backend import SecretStreamBackend
from crypt_stream.exceptions import AuthenticationError


def test_manager_encrypt_decrypt(tmp_path):
    secret_key = key.generate()
    original = tmp_path / "original.txt"
    content = b"Contenido secreto de prueba."

    original.write_bytes(content)

    with Manager(secret_key) as manager:
        result = manager.file.encrypt(original)

        assert result == original
        encrypted_content = original.read_bytes()
        assert encrypted_content != content

        result = manager.file.decrypt(original)

        assert result == original
        assert original.read_bytes() == content


def test_manager_accepts_base64_key():
    secret_key = key.generate()
    encoded_key = key.encode(secret_key)

    with Manager(key=encoded_key) as manager:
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

    original = tmp_path / "original.txt"
    content = b"Prueba con clave codificada en Base64"
    original.write_bytes(content)

    with Manager(key=encoded_key) as manager:
        manager.file.encrypt(original)
        manager.file.decrypt(original)

    assert original.read_bytes() == content


def test_manager_rejects_invalid_key_length():
    with pytest.raises(ValueError):
        Manager(key=b"too short")


def test_manager_wrong_key_fails(tmp_path):
    original = tmp_path / "original.txt"
    content = b"Secret data"
    original.write_bytes(content)

    correct_key = key.generate()
    wrong_key = key.generate()

    with Manager(correct_key) as manager:
        manager.file.encrypt(original)

    encrypted_content = original.read_bytes()

    with Manager(wrong_key) as manager:
        with pytest.raises(AuthenticationError):
            manager.file.decrypt(original)

    assert original.read_bytes() == encrypted_content


def test_file_manager_encrypt_decrypt(tmp_path):
    secret_key = key.generate()
    original = tmp_path / "documento.txt"
    content = b"Prueba de la nueva API"

    original.write_bytes(content)

    with Manager(secret_key) as manager:
        encrypted = manager.file.encrypt(original)

        assert encrypted == original
        assert encrypted.exists()
        assert encrypted.read_bytes() != content

        decrypted = manager.file.decrypt(original)

        assert decrypted == original
        assert decrypted.read_bytes() == content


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
    manager.close()

    encrypted = tmp_path / "documento.txt.enc"
    encrypted.write_bytes(b"Contenido de prueba")

    with pytest.raises(RuntimeError, match="cerrado"):
        manager.file.decrypt(encrypted)
