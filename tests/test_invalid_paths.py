import pytest
import fscryptography


def test_reject_missing_source(tmp_path):
    manager = fscryptography.Manager(
        key=fscryptography.key.generate()
    )

    try:
        source = tmp_path / "no_existe.txt"
        destination = tmp_path / "resultado.enc"

        with pytest.raises(FileNotFoundError):
            manager.encrypt(source, destination)

        assert not destination.exists()

    finally:
        manager.close()


def test_reject_missing_destination_directory(tmp_path):
    manager = fscryptography.Manager(
        key=fscryptography.key.generate()
    )

    try:
        source = tmp_path / "original.txt"
        destination = tmp_path / "directorio_inexistente" / "resultado.enc"

        source.write_text("Contenido de prueba", encoding="utf-8")

        with pytest.raises(FileNotFoundError):
            manager.encrypt(source, destination)

        assert not destination.exists()

    finally:
        manager.close()
