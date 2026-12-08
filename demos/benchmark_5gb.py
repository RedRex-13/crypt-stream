
from pathlib import Path
import time

import crypt_stream


SOURCE = Path("prueba_original_5gb.bin")
KEY_FILE = Path("benchmark_5gb.key")


def main():
    if not SOURCE.is_file():
        raise FileNotFoundError(
            f"No se encuentra el archivo de prueba: {SOURCE}"
        )

    if KEY_FILE.exists():
        raise FileExistsError(
            f"Ya existe {KEY_FILE}. No se sobrescribirá para evitar "
            "perder una clave anterior."
        )

    file_size = SOURCE.stat().st_size
    secret_key = crypt_stream.key.generate()

    # Guardamos la clave codificada para poder descifrar el archivo
    # posteriormente con decrypt_benchmark_5gb.py.
    KEY_FILE.write_text(
        crypt_stream.key.encode(secret_key),
        encoding="ascii",
    )

    print(f"Archivo: {SOURCE}")
    print(f"Tamaño: {file_size / (1024 ** 3):.2f} GiB")
    print("Iniciando cifrado in-place...")

    start = time.perf_counter()

    try:
        with crypt_stream.Manager(key=secret_key) as manager:
            manager.file.encrypt(SOURCE)

    except Exception:
        # Si el cifrado falla, conservamos la clave para permitir
        # investigar el estado del archivo y evitar perderla.
        print("El cifrado ha fallado.")
        print(f"La clave se conserva en: {KEY_FILE}")
        raise

    elapsed = time.perf_counter() - start
    throughput = file_size / elapsed / (1024 ** 2)

    print("Cifrado completado.")
    print(f"Archivo cifrado: {SOURCE}")
    print(f"Tiempo: {elapsed:.2f} segundos")
    print(f"Velocidad media: {throughput:.2f} MiB/s")
    print(f"Clave guardada en: {KEY_FILE}")
    print()
    print("IMPORTANTE: protege la clave. Sin ella no podrás descifrar el archivo.")


if __name__ == "__main__":
    main()
