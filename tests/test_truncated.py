import pytest
import fscryptography


def test_reject_truncated_file(tmp_path):
    secret_key = fscryptography.key.generate()
    manager = fscryptography.Manager(key=secret_key)

    original = tmp_path / "original.txt"
    encrypted = tmp_path / "original.txt.enc"
    truncated = tmp_path / "original_truncated.enc"
    output = tmp_path / "original_truncated.dec"

    original.write_text(
        "Contenido para comprobar archivos cifrados incompletos.",
        encoding="utf-8",
    )

    try:
        # Crear el archivo cifrado.
        manager.encrypt(original, encrypted)

        # Copiarlo y eliminar los últimos 10 bytes.
        truncated.write_bytes(encrypted.read_bytes())

        with truncated.open("r+b") as file:
            file.seek(-10, 2)
            file.truncate()

        # El descifrado debe rechazar el archivo incompleto.
        with pytest.raises(Exception):
            manager.decrypt(truncated, output)

        assert not output.exists()

    finally:
        manager.close()
