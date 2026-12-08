import pytest
import fscryptography
from nacl.exceptions import CryptoError
from fscryptography.exceptions import AuthenticationError

def test_reject_wrong_key(tmp_path):
    correct_key = fscryptography.key.generate()
    wrong_key = fscryptography.key.generate()

    original = tmp_path / "original.txt"
    encrypted = tmp_path / "original.txt.enc"
    output = tmp_path / "wrong_key.dec"

    original.write_text(
        "Contenido protegido con una clave específica.",
        encoding="utf-8",
    )

    # Cifrar utilizando la clave correcta.
    manager = fscryptography.Manager(key=correct_key)

    try:
        manager.encrypt(original, encrypted)
    finally:
        manager.close()

    # Intentar descifrar utilizando una clave diferente.
    manager = fscryptography.Manager(key=wrong_key)

    try:
        with pytest.raises(AuthenticationError):
            manager.decrypt(encrypted, output)

        assert not output.exists()

    finally:
        manager.close()
