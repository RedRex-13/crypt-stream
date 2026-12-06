import fscryptography


def test_decrypt_with_persisted_key(tmp_path):
    # Generar una clave y guardarla codificada en Base64.
    secret_key = fscryptography.key.generate()
    encoded_key = fscryptography.key.encode(secret_key)

    key_file = tmp_path / "secret.key"
    key_file.write_text(encoded_key, encoding="ascii")

    # Crear un archivo original.
    original = tmp_path / "original.txt"
    original.write_text(
        "Prueba de persistencia de claves.",
        encoding="utf-8",
    )

    encrypted = tmp_path / "original.txt.enc"
    decrypted = tmp_path / "original.txt.dec"

    # Cifrar con la clave original.
    manager = fscryptography.Manager(key=secret_key)
    manager.encrypt(original, encrypted)
    manager.close()

    # Recuperar la clave desde el archivo Base64.
    recovered_key = fscryptography.key.decode(
        key_file.read_text(encoding="ascii")
    )

    # Descifrar con un nuevo gestor.
    manager = fscryptography.Manager(key=recovered_key)
    manager.decrypt(encrypted, decrypted)
    manager.close()

    assert decrypted.read_bytes() == original.read_bytes()

