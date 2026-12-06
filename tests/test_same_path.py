import pytest
import fscryptography


def test_reject_same_source_and_destination(tmp_path):
    source = tmp_path / "original.txt"
    original_content = b"Contenido original que debe permanecer intacto."

    source.write_bytes(original_content)

    manager = fscryptography.Manager(
        key=fscryptography.key.generate()
    )

    try:
        # Intentar cifrar sobre el archivo original.
        with pytest.raises(ValueError):
            manager.encrypt(source, source)

        assert source.read_bytes() == original_content

        # Intentar descifrar sobre el archivo original.
        with pytest.raises(ValueError):
            manager.decrypt(source, source)

        assert source.read_bytes() == original_content

    finally:
        manager.close()
