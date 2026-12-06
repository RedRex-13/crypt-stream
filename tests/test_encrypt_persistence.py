import fscryptography


def test_encrypt_with_persisted_key(tmp_path):
    # Generar una clave nueva.
    secret_key = fscryptography.key.generate()

    # Codificarla en Base64 y guardarla.
    encoded_key = fscryptography.key.encode(secret_key)
    key_file = tmp_path / "secret.key"
    key_file.write_text(encoded_key, encoding="ascii")

    # Crear un archivo original.
    original = tmp_path / "original.txt"
    original.write_text(
        "Prueba de cifrado con clave persistente.",
        encoding="utf-8",
    )

    encrypted = tmp_path / "original.txt.enc"

    # Cifrar el archivo.
    manager = fscryptography.Manager(key=secret_key)
    manager.encrypt(original, encrypted)
    manager.close()

    # Recuperar la clave guardada y comprobar que coincide.
    recovered_key = fscryptography.key.decode(
        key_file.read_text(encoding="ascii")
    )

    assert recovered_key == secret_key
    assert encrypted.exists()
    assert encrypted.stat().st_size > 0
