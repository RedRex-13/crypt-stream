import pytest
import fscryptography
from fscryptography.exceptions import AuthenticationError

def test_reject_extra_data(tmp_path):
    secret_key = fscryptography.key.generate()
    manager = fscryptography.Manager(key=secret_key)

    original = tmp_path / "original.txt"
    encrypted = tmp_path / "original.txt.enc"
    modified = tmp_path / "original_extra.enc"
    output = tmp_path / "original_extra.dec"

    original.write_text(
        "Contenido original para la prueba de integridad.",
        encoding="utf-8",
    )

    # Cifrar el archivo.
    manager.encrypt(original, encrypted)

    # Copiar el cifrado y añadir datos adicionales.
    modified.write_bytes(encrypted.read_bytes() + b"DATOS_EXTRA_NO_AUTENTICADOS")

    # Comprobar que los datos adicionales son rechazados.
    try:
        with pytest.raises(AuthenticationError):
            manager.decrypt(modified, output)

        assert not output.exists()

    finally:
        manager.close()
