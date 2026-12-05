from pathlib import Path
import fscryptography

TEST_DIR = Path("cifrado_prueba")

# Generar una clave y crear el gestor
secret_key = fscryptography.key.generate()
manager = fscryptography.Manager(key=secret_key)

files = [
    "original.txt",
    "large.bin",
    "empty.txt",
]

for filename in files:
    source = TEST_DIR / filename
    encrypted = TEST_DIR / f"{filename}.enc"
    decrypted = TEST_DIR / f"{filename}.dec"

    print(f"\nProbando: {filename}")

    manager.encrypt(source, encrypted)
    print("  [OK] Cifrado")

    manager.decrypt(encrypted, decrypted)
    print("  [OK] Descifrado")

    assert source.read_bytes() == decrypted.read_bytes()
    print("  [OK] Contenido idéntico")

print("\nTodas las pruebas han terminado correctamente.")