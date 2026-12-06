
import filecmp
import os

import fscryptography


def test_real_file_types(tmp_path):
    manager = fscryptography.Manager(
        key=fscryptography.key.generate()
    )

    files = {
        "original.txt": b"Contenido de prueba con texto normal.",
        "large.bin": os.urandom(10 * 1024 * 1024),
        "empty.txt": b"",
    }

    try:
        for filename, content in files.items():
            source = tmp_path / filename
            encrypted = tmp_path / f"{filename}.enc"
            decrypted = tmp_path / f"{filename}.dec"

            source.write_bytes(content)

            manager.encrypt(source, encrypted)
            manager.decrypt(encrypted, decrypted)

            assert encrypted.exists()
            assert decrypted.exists()
            assert filecmp.cmp(source, decrypted, shallow=False)

    finally:
        manager.close()
