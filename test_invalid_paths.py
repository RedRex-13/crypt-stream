from pathlib import Path

import fscryptography

TEST_DIR = Path("cifrado_prueba")

key = fscryptography.key.generate()
manager = fscryptography.Manager(key=key)

# Caso 1: archivo de origen inexistente
try:
    manager.encrypt(
        TEST_DIR / "no_existe.txt",
        TEST_DIR / "resultado.enc"
    )
    raise AssertionError("Se aceptó un archivo inexistente")

except FileNotFoundError:
    print("[OK] Se rechazó el archivo de origen inexistente.")

# Caso 2: directorio de destino inexistente
try:
    manager.encrypt(
        TEST_DIR / "original.txt",
        TEST_DIR / "directorio_inexistente" / "resultado.enc"
    )
    raise AssertionError("Se aceptó un directorio de destino inexistente")

except FileNotFoundError:
    print("[OK] Se rechazó el directorio de destino inexistente.")

print("Pruebas de rutas superadas.")
