
from pathlib import Path

import fscryptography

TEST_DIR = Path("cifrado_prueba")
SOURCE = TEST_DIR / "original.txt"

original_content = SOURCE.read_bytes()

key = fscryptography.key.generate()
manager = fscryptography.Manager(key=key)

# Intentar cifrar sobre el archivo original
try:
    manager.encrypt(SOURCE, SOURCE)
    raise AssertionError("Se permitió cifrar sobre el archivo original")
except ValueError:
    print("[OK] Se rechazó el cifrado sobre el mismo archivo.")

assert SOURCE.read_bytes() == original_content

# Intentar descifrar sobre el archivo original
try:
    manager.decrypt(SOURCE, SOURCE)
    raise AssertionError("Se permitió descifrar sobre el archivo original")
except ValueError:
    print("[OK] Se rechazó el descifrado sobre el mismo archivo.")

assert SOURCE.read_bytes() == original_content

print("[OK] El contenido original permanece intacto.")
print("Prueba de rutas iguales superada.")
