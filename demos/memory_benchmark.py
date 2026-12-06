import os
import tempfile
import threading
from pathlib import Path
import filecmp
import psutil
import fscryptography


FILE_SIZE = 100 * 1024 * 1024  # 100 MiB
CHUNK_SIZE = 1024 * 1024       # 1 MiB

process = psutil.Process(os.getpid())


def create_test_file(path: Path):
    """Genera un archivo de prueba por bloques."""
    with path.open("wb") as file:
        remaining = FILE_SIZE

        while remaining:
            chunk_size = min(CHUNK_SIZE, remaining)
            file.write(os.urandom(chunk_size))
            remaining -= chunk_size


def measure_peak(operation):
    """Mide aproximadamente el pico de memoria RSS."""
    baseline = process.memory_info().rss
    peak = [baseline]
    stop = threading.Event()

    def monitor():
        while not stop.is_set():
            current = process.memory_info().rss
            peak[0] = max(peak[0], current)
            stop.wait(0.005)

    thread = threading.Thread(target=monitor)
    thread.start()

    try:
        operation()
    finally:
        stop.set()
        thread.join()

    difference_mb = (peak[0] - baseline) / (1024 ** 2)

    print(f"Memoria inicial: {baseline / (1024 ** 2):.2f} MB")
    print(f"Pico de memoria: {peak[0] / (1024 ** 2):.2f} MB")
    print(f"Aumento máximo: {difference_mb:.2f} MB")


def main():
    with tempfile.TemporaryDirectory() as directory:
        test_dir = Path(directory)

        source = test_dir / "memory_test.bin"
        encrypted = test_dir / "memory_test.bin.enc"
        decrypted = test_dir / "memory_test.bin.dec"

        print("Generando archivo de prueba...")
        create_test_file(source)

        manager = fscryptography.Manager(
            key=fscryptography.key.generate()
        )

        try:
            print(f"\nTamaño del archivo: {source.stat().st_size / (1024 ** 2):.2f} MiB")

            print("\nCIFRADO")
            measure_peak(lambda: manager.encrypt(source, encrypted))

            print("\nDESCIFRADO")
            measure_peak(lambda: manager.decrypt(encrypted, decrypted))

            assert source.stat().st_size == decrypted.stat().st_size
            assert filecmp.cmp(source, decrypted, shallow=False)
            print("\nIntegridad: CORRECTA")
            print("Benchmark terminado.")

        finally:
            manager.close()


if __name__ == "__main__":
    main()
