
from pathlib import Path

import fscryptography
from nacl.exceptions import CryptoError

TEST_DIR = Path("cifrado_prueba")

encrypted = TEST_DIR / "original.txt.enc"
output = TEST_DIR / "wrong_key.dec"

# Generar una clave distinta de la utilizada para cifrar
wrong_key = fscryptography.key.generate()
manager = fscryptography.Manager(key=wrong_key)

try:
    manager.decrypt(encrypted, output)
    raise AssertionError("ERROR: se aceptó una clave incorrecta")

except CryptoError:
    print("[OK] Se rechazó la clave incorrecta.")

assert not output.exists(), "ERROR: se generó un archivo de salida"

print("[OK] No se generó ningún archivo descifrado.")
print("Prueba de clave incorrecta superada.")
