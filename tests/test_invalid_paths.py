import pytest

import crypt_stream


def test_reject_missing_source(tmp_path):
    manager = crypt_stream.Manager(
        key=crypt_stream.key.generate()
    )

    try:
        source = tmp_path / "no_existe.txt"

        with pytest.raises(FileNotFoundError):
            manager.file.encrypt(source)

    finally:
        manager.close()


def test_reject_missing_parent_directory(tmp_path):
    manager = crypt_stream.Manager(
        key=crypt_stream.key.generate()
    )

    try:
        source = tmp_path / "directorio_inexistente" / "original.txt"

        with pytest.raises(FileNotFoundError):
            manager.file.encrypt(source)

        assert not source.parent.exists()

    finally:
        manager.close()
