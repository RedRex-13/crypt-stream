from pathlib import Path
import time

import crypt_stream


SOURCE = Path("prueba_original_5gb.bin")
KEY_FILE = Path("benchmark_5gb.key")


def main():
    if not SOURCE.is_file():
        raise FileNotFoundError(
            f"No se encuentra el archivo que se va a descifrar: {SOURCE}"
        )

    if not KEY_FILE.is_file():
        raise FileNotFoundError(
            f"No se encuentra la clave: {KEY_FILE}"
        )

    encoded_key = KEY_FILE.read_text(encoding="ascii").strip()
    secret_key = crypt_stream.key.decode(encoded_key)

    encrypted_size = SOURCE.stat().st_size

    print(f"Archivo: {SOURCE}")
    print(f"Tamaño cifrado: {encrypted_size / (1024 ** 3):.2f} GiB")
    print("Iniciando descifrado in-place...")

    start = time.perf_counter()

    with crypt_stream.Manager(key=secret_key) as manager:
        manager.file.decrypt(SOURCE)

    elapsed = time.perf_counter() - start
    restored_size = SOURCE.stat().st_size
    throughput = encrypted_size / elapsed / (1024 ** 2)

    print("Descifrado completado.")
    print(f"Archivo restaurado: {SOURCE}")
    print(f"Tamaño restaurado: {restored_size / (1024 ** 3):.2f} GiB")
    print(f"Tiempo: {elapsed:.2f} segundos")
    print(f"Velocidad media: {throughput:.2f} MiB/s")


if __name__ == "__main__":
    main()
