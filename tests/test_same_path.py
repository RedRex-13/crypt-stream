import crypt_stream


def test_encrypt_and_decrypt_same_path(tmp_path):
    source = tmp_path / "original.txt"
    original_content = b"Contenido original que debe permanecer intacto."

    source.write_bytes(original_content)

    with crypt_stream.Manager(
        key=crypt_stream.key.generate()
    ) as manager:

        encrypted_path = manager.file.encrypt(source)

        assert encrypted_path == source
        assert source.exists()
        assert source.read_bytes() != original_content

        decrypted_path = manager.file.decrypt(source)

        assert decrypted_path == source
        assert source.exists()
        assert source.read_bytes() == original_content
