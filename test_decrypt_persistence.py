from pathlib import Path
import fscryptography

TEST_DIR = Path("cifrado_prueba")

# Recuperar la clave guardada
encoded_key = (TEST_DIR / "secret.key").read_text(encoding="ascii")
secret_key = fscryptography.key.decode(encoded_key)

# Crear el gestor con la clave recuperada
manager = fscryptography.Manager(key=secret_key)

# Descifrar el archivo
manager.decrypt(
    TEST_DIR / "original.txt.enc",
    TEST_DIR / "original.txt.dec",
)

# Comprobar que el contenido es idéntico
original = (TEST_DIR / "original.txt").read_bytes()
decrypted = (TEST_DIR / "original.txt.dec").read_bytes()

assert original == decrypted

print("Clave recuperada correctamente.")
print("Archivo descifrado correctamente.")
print("El contenido original es idéntico.")
