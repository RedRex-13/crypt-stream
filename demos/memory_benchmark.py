from pathlib import Path
import filecmp
import os
import shutil
import tempfile
import time

import psutil
import crypt_stream


FILE_SIZE_MB = 256
WRITE_BLOCK_SIZE = 1024 * 1024  # 1 MiB


def create_test_file(path: Path, size_mb: int):
    remaining = size_mb * 1024 * 1024

    with path.open("wb") as file:
        while remaining > 0:
            chunk_size = min(WRITE_BLOCK_SIZE, remaining)
            file.write(os.urandom(chunk_size))
            remaining -= chunk_size


def get_memory_mb(process):
    return process.memory_info().rss / (1024 * 1024)


def main():
    process = psutil.Process(os.getpid())

    with tempfile.TemporaryDirectory(prefix="crypt_stream_benchmark_") as temp:
        directory = Path(temp)

        target = directory / "documento.bin"
        reference = directory / "referencia.bin"

        print(f"Creando archivo de prueba de {FILE_SIZE_MB} MiB...")
        create_test_file(target, FILE_SIZE_MB)

        # La referencia solo pertenece al benchmark.
        # La biblioteca no crea ni conserva esta copia.
        shutil.copyfile(target, reference)

        secret_key = crypt_stream.key.generate()

        print(f"Tamaño del archivo: {target.stat().st_size / (1024 ** 2):.2f} MiB")
        print(f"Memoria RSS antes del cifrado: {get_memory_mb(process):.2f} MiB")

        print("\nIniciando cifrado...")
        start = time.perf_counter()

        with crypt_stream.Manager(key=secret_key) as manager:
            manager.file.encrypt(target)

        encryption_time = time.perf_counter() - start

        print("Cifrado completado.")
        print(f"Tiempo de cifrado: {encryption_time:.2f} segundos")
        print(f"Memoria RSS después del cifrado: {get_memory_mb(process):.2f} MiB")

        print("\nIniciando descifrado...")
        start = time.perf_counter()

        with crypt_stream.Manager(key=secret_key) as manager:
            manager.file.decrypt(target)

        decryption_time = time.perf_counter() - start

        print("Descifrado completado.")
        print(f"Tiempo de descifrado: {decryption_time:.2f} segundos")
        print(f"Memoria RSS después del descifrado: {get_memory_mb(process):.2f} MiB")

        print("\nComprobando integridad del resultado...")

        if not filecmp.cmp(target, reference, shallow=False):
            raise RuntimeError(
                "El archivo descifrado no coincide con el original."
            )

        print("Verificación correcta: los archivos son idénticos.")

        original_size = reference.stat().st_size
        encryption_speed = (
            original_size / encryption_time / (1024 ** 2)
            if encryption_time > 0 else 0
        )
        decryption_speed = (
            original_size / decryption_time / (1024 ** 2)
            if decryption_time > 0 else 0
        )

        print("\nResumen")
        print(f"Tamaño procesado: {original_size / (1024 ** 2):.2f} MiB")
        print(f"Cifrado: {encryption_time:.2f} s ({encryption_speed:.2f} MiB/s)")
        print(f"Descifrado: {decryption_time:.2f} s ({decryption_speed:.2f} MiB/s)")
        print("Integridad: correcta")


if __name__ == "__main__":
    main()
