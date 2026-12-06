from fscryptography.backend import SecretStreamBackend
from nacl.bindings import crypto_secretstream_xchacha20poly1305_keygen


def test_file_encrypt_decrypt(tmp_path):
    key = crypto_secretstream_xchacha20poly1305_keygen()
    backend = SecretStreamBackend()

    original = tmp_path / "original.txt"
    encrypted = tmp_path / "original.enc"
    recovered = tmp_path / "recuperado.txt"

    original.write_text(
        "Prueba de cifrado y descifrado de archivos.",
        encoding="utf-8",
    )

    backend.encrypt_file(original, encrypted, key)
    backend.decrypt_file(encrypted, recovered, key)

    assert encrypted.exists()
    assert recovered.read_bytes() == original.read_bytes()

