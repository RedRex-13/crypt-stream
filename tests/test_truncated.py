import pytest

import crypt_stream


def test_reject_truncated_file(tmp_path):
    secret_key = crypt_stream.key.generate()

    original = tmp_path / "original.txt"
    content = b"Contenido para comprobar archivos cifrados incompletos."
    original.write_bytes(content)

    with crypt_stream.Manager(key=secret_key) as manager:
        manager.file.encrypt(original)

    encrypted_content = original.read_bytes()

    # Eliminar los últimos 10 bytes del archivo cifrado.
    truncated_content = encrypted_content[:-10]
    original.write_bytes(truncated_content)

    with crypt_stream.Manager(key=secret_key) as manager:
        with pytest.raises(Exception):
            manager.file.decrypt(original)

    # El archivo truncado debe conservarse tras el error.
    assert original.read_bytes() == truncated_content
