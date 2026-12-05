import shutil
from pathlib import Path

import fscryptography

TEST_DIR = Path("cifrado_prueba")

original = TEST_DIR / "original.txt.enc"
truncated = TEST_DIR / "original_truncated.enc"
output = TEST_DIR / "original_truncated.dec"
key_file = TEST_DIR / "secret.key"

secret_key = fscryptography.key.decode(
    key_file.read_text(encoding="ascii")
)

manager = fscryptography.Manager(key=secret_key)

# Crear una copia y eliminar los últimos 10 bytes
shutil.copyfile(original, truncated)

with truncated.open("r+b") as file:
    file.seek(-10, 2)
    file.truncate()

# Intentar descifrar el archivo incompleto
try:
    manager.decrypt(truncated, output)
    raise AssertionError("ERROR: se aceptó un archivo truncado")

except Exception as error:
    print(f"[OK] Se rechazó el archivo truncado: {type(error).__name__}")

assert not output.exists(), "ERROR: se ha generado un archivo de salida"

print("[OK] No se ha generado ningún archivo descifrado.")
print("Prueba de truncamiento superada.")
