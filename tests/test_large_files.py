import filecmp
import os

import pytest
from nacl.bindings import crypto_secretstream_xchacha20poly1305_keygen

from fscryptography.backend import SecretStreamBackend


@pytest.mark.parametrize(
    "size",
    [
        0,
        1024,
        10 * 1024 * 1024,
        100 * 1024 * 1024,
    ],
    ids=["empty", "small", "medium", "large"],
)
def test_large_file_roundtrip(tmp_path, size):
    key = crypto_secretstream_xchacha20poly1305_keygen()
    backend = SecretStreamBackend()

    original = tmp_path / "original.bin"
    encrypted = tmp_path / "original.bin.enc"
    recovered = tmp_path / "recovered.bin"

    # Generar el archivo por bloques de 64 KiB.
    with original.open("wb") as file:
        remaining = size

        while remaining:
            chunk_size = min(64 * 1024, remaining)
            file.write(os.urandom(chunk_size))
            remaining -= chunk_size

    backend.encrypt_file(original, encrypted, key)
    backend.decrypt_file(encrypted, recovered, key)

    assert encrypted.exists()
    assert recovered.exists()
    assert filecmp.cmp(original, recovered, shallow=False)
