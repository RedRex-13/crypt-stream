
import pytest

from fscryptography.manager import Manager


KEY = b"0123456789abcdef0123456789abcdef"


def test_encrypt_and_decrypt_in_place(tmp_path):
    file_path = tmp_path / "documento.txt"
    original = b"Contenido secreto de prueba" * 100

    file_path.write_bytes(original)

    manager = Manager(KEY)

    manager.encrypt_in_place(file_path)

    encrypted = file_path.read_bytes()
    assert encrypted != original

    manager.decrypt_in_place(file_path)

    assert file_path.read_bytes() == original

    manager.close()


def test_failed_decrypt_preserves_original(tmp_path):
    file_path = tmp_path / "documento.enc"

    manager_correct = Manager(KEY)
    manager_correct.encrypt_in_place if False else None

    # Crear un archivo cifrado válido.
    source = tmp_path / "source.txt"
    source.write_bytes(b"Contenido que debe permanecer protegido")
    manager_correct.encrypt(source, file_path)

    original_encrypted = file_path.read_bytes()

    manager_wrong = Manager(b"abcdef0123456789abcdef0123456789")

    with pytest.raises(Exception):
        manager_wrong.decrypt_in_place(file_path)

    assert file_path.read_bytes() == original_encrypted

    manager_correct.close()
    manager_wrong.close()

def test_reject_symlink(tmp_path):
    real_file = tmp_path / "real.txt"
    link_file = tmp_path / "link.txt"

    real_file.write_text("contenido")
    link_file.symlink_to(real_file)

    manager = Manager(KEY)

    with pytest.raises(ValueError):
        manager.encrypt_in_place(link_file)

    assert real_file.read_text() == "contenido"

    manager.close()


def test_detects_file_changed_during_encryption(tmp_path, monkeypatch):
    from fscryptography.backend import SecretStreamBackend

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

    manager = Manager(KEY)

    with pytest.raises(RuntimeError, match="ha cambiado"):
        manager.encrypt_in_place(file_path)

    # La modificación externa permanece; nuestro cifrado no la sustituye.
    assert file_path.read_bytes() == original + b" cambio externo"

    # No debe quedar ningún temporal abandonado.
    assert list(tmp_path.glob(".documento.txt.*.tmp")) == []

    manager.close()
