
from pathlib import Path
import fscryptography

TEST_DIR = Path("cifrado_prueba")

# Generar una clave nueva
secret_key = fscryptography.key.generate()

# Convertirla a Base64 y guardarla
encoded_key = fscryptography.key.encode(secret_key)
(TEST_DIR / "secret.key").write_text(encoded_key, encoding="ascii")

# Crear el gestor
manager = fscryptography.Manager(key=secret_key)

# Cifrar el archivo
manager.encrypt(
    TEST_DIR / "original.txt",
    TEST_DIR / "original.txt.enc",
)

print("Archivo cifrado correctamente.")
print("Clave guardada en Base64.")
