import pytest

from crypt_stream.manager import Manager
from crypt_stream.backend import SecretStreamBackend
from crypt_stream.exceptions import AuthenticationError


KEY = b"0123456789abcdef0123456789abcdef"


def test_encrypt_and_decrypt_in_place(tmp_path):
    file_path = tmp_path / "documento.txt"
    original = b"Contenido secreto de prueba" * 100

    file_path.write_bytes(original)

    with Manager(KEY) as manager:
        result = manager.file.encrypt(file_path)

        assert result == file_path

        encrypted = file_path.read_bytes()
        assert encrypted != original

        result = manager.file.decrypt(file_path)

        assert result == file_path
        assert file_path.read_bytes() == original


def test_failed_decrypt_preserves_original(tmp_path):
    file_path = tmp_path / "documento.enc"
    source = tmp_path / "source.txt"

    source.write_bytes(
        b"Contenido que debe permanecer protegido"
    )

    backend = SecretStreamBackend()
    backend.encrypt_file(source, file_path, KEY)

    original_encrypted = file_path.read_bytes()

    wrong_key = b"abcdef0123456789abcdef0123456789"

    with Manager(wrong_key) as manager:
        with pytest.raises(AuthenticationError):
            manager.file.decrypt(file_path)

    assert file_path.read_bytes() == original_encrypted


def test_reject_symlink(tmp_path):
    real_file = tmp_path / "real.txt"
    link_file = tmp_path / "link.txt"

    real_file.write_text("contenido")
    link_file.symlink_to(real_file)

    with Manager(KEY) as manager:
        with pytest.raises(ValueError):
            manager.file.encrypt(link_file)

    assert real_file.read_text() == "contenido"


def test_detects_file_changed_during_encryption(
    tmp_path,
    monkeypatch,
):
    file_path = tmp_path / "documento.txt"
    original = b"Contenido original"
    file_path.write_bytes(original)

    real_encrypt_file = SecretStreamBackend.encrypt_file

    def encrypt_and_modify(self, source, destination, key):
        real_encrypt_file(self, source, destination, key)

        # Simular que otro proceso modifica el original.
        with open(source, "ab") as file:
            file.write(b" cambio externo")

    monkeypatch.setattr(
        SecretStreamBackend,
        "encrypt_file",
        encrypt_and_modify,
    )

    with Manager(KEY) as manager:
        with pytest.raises(RuntimeError, match="ha cambiado"):
            manager.file.encrypt(file_path)

    assert file_path.read_bytes() == original + b" cambio externo"

    # No debe quedar ningún directorio temporal abandonado.
    temporary_entries = [
        path for path in tmp_path.glob(".documento.txt.*")
        if path.is_dir()
    ]
    assert temporary_entries == []
