import pytest

import crypt_stream
from crypt_stream.exceptions import AuthenticationError


def test_reject_tampered_file(tmp_path):
    secret_key = crypt_stream.key.generate()

    original = tmp_path / "original.txt"
    content = "Contenido para comprobar la integridad criptográfica.".encode("utf-8")
    original.write_bytes(content)

    with crypt_stream.Manager(key=secret_key) as manager:
        manager.file.encrypt(original)

    # Guardar una copia del cifrado para comprobar que no se modifica.
    encrypted_content = original.read_bytes()

    # Alterar un byte del contenido cifrado.
    with original.open("r+b") as file:
        file.seek(29)
        byte = file.read(1)
        assert byte, "No hay contenido cifrado que modificar"

        file.seek(29)
        file.write(bytes([byte[0] ^ 1]))

    tampered_content = original.read_bytes()
    assert tampered_content != encrypted_content

    with crypt_stream.Manager(key=secret_key) as manager:
        with pytest.raises(AuthenticationError):
            manager.file.decrypt(original)

    # El archivo manipulado debe permanecer intacto tras el fallo.
    assert original.read_bytes() == tampered_content
