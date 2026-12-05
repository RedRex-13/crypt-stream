
import shutil
from pathlib import Path

import fscryptography
from nacl.exceptions import CryptoError

TEST_DIR = Path("cifrado_prueba")

original = TEST_DIR / "original.txt.enc"
tampered = TEST_DIR / "original_tampered.enc"
output = TEST_DIR / "original_tampered.dec"
key_file = TEST_DIR / "secret.key"

# Recuperar la clave guardada
secret_key = fscryptography.key.decode(
    key_file.read_text(encoding="ascii")
)

manager = fscryptography.Manager(key=secret_key)

# Crear una copia del archivo cifrado
shutil.copyfile(original, tampered)

# Modificar un byte del contenido cifrado.
# Los primeros 29 bytes contienen la cabecera del formato.
with tampered.open("r+b") as file:
    file.seek(29)
    byte = file.read(1)
    file.seek(29)
    file.write(bytes([byte[0] ^ 1]))

# Intentar descifrar el archivo alterado
try:
    manager.decrypt(tampered, output)
    raise AssertionError("ERROR: se aceptó un archivo alterado")

except CryptoError:
    print("[OK] Se detectó la alteración del contenido cifrado.")

# Comprobar que no se ha generado un archivo de salida
assert not output.exists(), "ERROR: se ha generado un archivo de salida"

print("[OK] No se ha generado ningún archivo descifrado.")
print("Prueba de integridad superada.")
