
import pytest

import crypt_stream
from crypt_stream.exceptions import AuthenticationError


def test_reject_extra_data(tmp_path):
    secret_key = crypt_stream.key.generate()

    original = tmp_path / "original.txt"
    content = b"Contenido original para la prueba de integridad."
    original.write_bytes(content)

    with crypt_stream.Manager(key=secret_key) as manager:
        manager.file.encrypt(original)

    # Añadir datos adicionales al archivo cifrado.
    encrypted_content = original.read_bytes()
    modified_content = encrypted_content + b"DATOS_EXTRA_NO_AUTENTICADOS"
    original.write_bytes(modified_content)

    with crypt_stream.Manager(key=secret_key) as manager:
        with pytest.raises(AuthenticationError):
            manager.file.decrypt(original)

    # El archivo con datos adicionales debe conservarse.
    assert original.read_bytes() == modified_content
