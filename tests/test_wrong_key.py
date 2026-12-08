import pytest

import crypt_stream
from crypt_stream.exceptions import AuthenticationError


def test_reject_wrong_key(tmp_path):
    correct_key = crypt_stream.key.generate()
    wrong_key = crypt_stream.key.generate()

    original = tmp_path / "original.txt"
    content = "Contenido protegido con una clave específica.".encode("utf-8")
    original.write_bytes(content)

    with crypt_stream.Manager(key=correct_key) as manager:
        manager.file.encrypt(original)

    encrypted_content = original.read_bytes()

    with crypt_stream.Manager(key=wrong_key) as manager:
        with pytest.raises(AuthenticationError):
            manager.file.decrypt(original)

    # La operación fallida no debe modificar el archivo cifrado.
    assert original.read_bytes() == encrypted_content
