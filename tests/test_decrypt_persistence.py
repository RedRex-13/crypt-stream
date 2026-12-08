import crypt_stream


def test_decrypt_with_persisted_key(tmp_path):
    secret_key = crypt_stream.key.generate()
    encoded_key = crypt_stream.key.encode(secret_key)

    key_file = tmp_path / "secret.key"
    key_file.write_text(encoded_key, encoding="ascii")

    original = tmp_path / "original.txt"
    content = b"Prueba de persistencia de claves."
    original.write_bytes(content)

    with crypt_stream.Manager(key=secret_key) as manager:
        manager.file.encrypt(original)

    encrypted_content = original.read_bytes()
    assert encrypted_content != content

    recovered_key = crypt_stream.key.decode(
        key_file.read_text(encoding="ascii")
    )

    with crypt_stream.Manager(key=recovered_key) as manager:
        manager.file.decrypt(original)

    assert original.read_bytes() == content
