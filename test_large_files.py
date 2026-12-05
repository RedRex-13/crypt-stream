
import os
import time
from pathlib import Path

from nacl.bindings import crypto_secretstream_xchacha20poly1305_keygen

from backend import SecretStreamBackend

key = crypto_secretstream_xchacha20poly1305_keygen()
backend = SecretStreamBackend()

# Archivos de prueba
tests = [
    ("empty.bin", 0),
    ("small.bin", 1024),
    ("medium.bin", 10 * 1024 * 1024),
    ("large.bin", 100 * 1024 * 1024),
]

for filename, size in tests:
    print(f"\nProbando {filename}: {size / (1024 * 1024):.2f} MB")

    original = Path(filename)
    encrypted = Path(filename + ".enc")
    recovered = Path(filename + ".recovered")

    # Generar archivo de prueba
    with original.open("wb") as file:
        remaining = size

        while remaining:
            chunk_size = min(64 * 1024, remaining)
            file.write(os.urandom(chunk_size))
            remaining -= chunk_size

    # Cifrar
    start = time.perf_counter()
    backend.encrypt_file(original, encrypted, key)
    encrypt_time = time.perf_counter() - start

    # Descifrar
    start = time.perf_counter()
    backend.decrypt_file(encrypted, recovered, key)
    decrypt_time = time.perf_counter() - start

    # Comparar archivos
    assert original.read_bytes() == recovered.read_bytes()

    print(f"Cifrado:   {encrypt_time:.3f} segundos")
    print(f"Descifrado: {decrypt_time:.3f} segundos")
    print("Integridad: CORRECTA")

print("\nTodas las pruebas han terminado correctamente.")
