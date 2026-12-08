
import pytest
import fscryptography
from fscryptography.exceptions import AuthenticationError

def test_reject_tampered_file(tmp_path):
    secret_key = fscryptography.key.generate()
    manager = fscryptography.Manager(key=secret_key)

    original = tmp_path / "original.txt"
    encrypted = tmp_path / "original.txt.enc"
    tampered = tmp_path / "original_tampered.enc"
    output = tmp_path / "original_tampered.dec"

    original.write_text(
        "Contenido para comprobar la integridad criptográfica.",
        encoding="utf-8",
    )

    try:
        # Cifrar el archivo original.
        manager.encrypt(original, encrypted)

        # Copiar el archivo cifrado.
        tampered.write_bytes(encrypted.read_bytes())

        # Alterar un byte del contenido cifrado.
        with tampered.open("r+b") as file:
            file.seek(29)
            byte = file.read(1)
            assert byte, "No hay contenido cifrado que modificar"

            file.seek(29)
            file.write(bytes([byte[0] ^ 1]))

        # El descifrado debe detectar la alteración.
        with pytest.raises(AuthenticationError):
            manager.decrypt(tampered, output)

            assert not output.exists()

    finally:
        manager.close()
