import shutil
from pathlib import Path

import fscryptography

TEST_DIR = Path("cifrado_prueba")

original = TEST_DIR / "original.txt.enc"
modified = TEST_DIR / "original_extra.enc"
output = TEST_DIR / "original_extra.dec"
key_file = TEST_DIR / "secret.key"

secret_key = fscryptography.key.decode(
    key_file.read_text(encoding="ascii")
)

manager = fscryptography.Manager(key=secret_key)

# Crear una copia y añadir datos al final
shutil.copyfile(original, modified)

with modified.open("ab") as file:
    file.write(b"DATOS_EXTRA_NO_AUTENTICADOS")

# Intentar descifrar
try:
    manager.decrypt(modified, output)
    raise AssertionError("ERROR: se aceptaron datos adicionales")

except Exception as error:
    print(f"[OK] Se rechazaron los datos adicionales: {type(error).__name__}")

assert not output.exists(), "ERROR: se ha generado un archivo de salida"

print("[OK] No se ha generado ningún archivo descifrado.")
print("Prueba de datos adicionales superada.")
