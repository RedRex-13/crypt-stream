"""Tests para el backend SecretStream."""
import os

import pytest
from nacl.bindings import (
    crypto_secretstream_xchacha20poly1305_KEYBYTES,
    crypto_secretstream_xchacha20poly1305_keygen,
)
from nacl.utils import random

from fscryptography.backend import SecretStreamBackend
from fscryptography.exceptions import AuthenticationError, InvalidFileError


@pytest.fixture
def key():
    return crypto_secretstream_xchacha20poly1305_keygen()


def test_roundtrip_single_segment(key):
    enc = SecretStreamBackend()
    header = enc.init_encrypt(key)
    ct = enc.encrypt_segment(b"hola mundo", final=True)

    dec = SecretStreamBackend()
    dec.init_decrypt(key, header)
    pt, is_final = dec.decrypt_segment(ct)

    assert pt == b"hola mundo" # la b significa cadena de bytes util para la cryptografia en este caso
    assert is_final is True


def test_roundtrip_multi_segment(key):
    enc = SecretStreamBackend()
    header = enc.init_encrypt(key)

    chunks = [b"part1", b"part2", b"part3-final"]
    cts = [enc.encrypt_segment(c, final=(i == len(chunks) - 1)) for i, c in enumerate(chunks)]

    dec = SecretStreamBackend()
    dec.init_decrypt(key, header)
    results = []
    for ct in cts:
        pt, is_final = dec.decrypt_segment(ct)
        results.append(pt)
        if is_final:
            break

    assert b"".join(results) == b"part1part2part3-final"


def test_wrong_key_fails(key):
    enc = SecretStreamBackend()
    header = enc.init_encrypt(key)
    ct = enc.encrypt_segment(b"secret", final=True)

    dec = SecretStreamBackend()
    dec.init_decrypt(random(32), header)
    with pytest.raises(AuthenticationError):
        dec.decrypt_segment(ct)

def test_ad_mismatch_fails(key):
    enc = SecretStreamBackend()
    header = enc.init_encrypt(key)
    ct = enc.encrypt_segment(b"data", ad=b"file1.txt", final=True)

    dec = SecretStreamBackend()
    dec.init_decrypt(key, header)
    with pytest.raises(AuthenticationError):
        dec.decrypt_segment(ct, ad=b"file2.txt")

def test_header_size(key):
    enc = SecretStreamBackend()
    header = enc.init_encrypt(key)
    assert len(header) == 24


def test_ciphertext_size(key):
    enc = SecretStreamBackend()
    enc.init_encrypt(key)
    ct = enc.encrypt_segment(b"12345", final=True)
    assert len(ct) == 5 + 17


def test_context_manager(key):
    with SecretStreamBackend() as enc:
        header = enc.init_encrypt(key)
        enc.encrypt_segment(b"ctx", final=True)
    assert enc._stream is None   


def test_file_roundtrip(tmp_path, key):
    source = tmp_path / "original.bin"
    encrypted = tmp_path / "encrypted.bin"
    recovered = tmp_path / "recovered.bin"

    original_data = b"contenido de prueba " * 10000
    source.write_bytes(original_data)

    backend = SecretStreamBackend()
    backend.encrypt_file(source, encrypted, key)

    encrypted_data = encrypted.read_bytes()

    assert encrypted_data.startswith(b"FSCR\x01")

    backend.decrypt_file(encrypted, recovered, key)

    assert recovered.read_bytes() == original_data


def test_empty_file_roundtrip(tmp_path, key):
    source = tmp_path / "empty.bin"
    encrypted = tmp_path / "empty.enc"
    recovered = tmp_path / "empty.recovered"

    source.write_bytes(b"")

    backend = SecretStreamBackend()
    backend.encrypt_file(source, encrypted, key)
    backend.decrypt_file(encrypted, recovered, key)

    assert recovered.read_bytes() == b""


def test_invalid_magic_fails(tmp_path, key):
    encrypted = tmp_path / "invalid.enc"
    output = tmp_path / "output.bin"

    encrypted.write_bytes(b"XXXX\x01" + b"\x00" * 24)

    backend = SecretStreamBackend()

    with pytest.raises(InvalidFileError, match="Formato"):
        backend.decrypt_file(encrypted, output, key)


def test_unsupported_version_fails(tmp_path, key):
    encrypted = tmp_path / "version.enc"
    output = tmp_path / "output.bin"

    encrypted.write_bytes(b"FSCR\x02" + b"\x00" * 24)

    backend = SecretStreamBackend()

    with pytest.raises(InvalidFileError, match="Versión"):
        backend.decrypt_file(encrypted, output, key)


def test_truncated_file_fails_without_output(tmp_path, key):
    source = tmp_path / "original.bin"
    encrypted = tmp_path / "encrypted.bin"
    truncated = tmp_path / "truncated.bin"
    output = tmp_path / "recovered.bin"

    source.write_bytes(b"contenido de prueba " * 1000)

    backend = SecretStreamBackend()
    backend.encrypt_file(source, encrypted, key)

    truncated.write_bytes(encrypted.read_bytes()[:-10])

    with pytest.raises(Exception):
        backend.decrypt_file(truncated, output, key)

    assert not output.exists()

def test_encrypt_does_not_overwrite_existing_destination(tmp_path):
    source = tmp_path / "source.txt"
    output = tmp_path / "encrypted.bin"

    source.write_bytes(b"contenido original")
    output.write_bytes(b"contenido que debe conservarse")

    backend = SecretStreamBackend()
    key = bytes(backend.KEY_SIZE)

    with pytest.raises(FileExistsError):
        backend.encrypt_file(source, output, key)

    assert output.read_bytes() == b"contenido que debe conservarse"


def test_decrypt_does_not_overwrite_existing_destination(tmp_path):
    source = tmp_path / "source.txt"
    encrypted = tmp_path / "encrypted.bin"
    output = tmp_path / "decrypted.txt"

    source.write_bytes(b"contenido original")

    backend = SecretStreamBackend()
    key = os.urandom(backend.KEY_SIZE)

    backend.encrypt_file(source, encrypted, key)

    output.write_bytes(b"contenido que debe conservarse")

    with pytest.raises(FileExistsError):
        backend.decrypt_file(encrypted, output, key)

    assert output.read_bytes() == b"contenido que debe conservarse"
