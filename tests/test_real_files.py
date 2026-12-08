import os
import filecmp

import crypt_stream


def test_real_file_types(tmp_path):
    files = {
        "original.txt": b"Contenido de prueba con texto normal.",
        "large.bin": os.urandom(10 * 1024 * 1024),
        "empty.txt": b"",
    }

    with crypt_stream.Manager(
        key=crypt_stream.key.generate()
    ) as manager:

        for filename, content in files.items():
            source = tmp_path / filename
            source.write_bytes(content)

            manager.file.encrypt(source)

            encrypted_content = source.read_bytes()
            assert encrypted_content != content or content == b""

            manager.file.decrypt(source)

            assert source.exists()
            assert source.read_bytes() == content
