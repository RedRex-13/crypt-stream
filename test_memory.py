
import os
import psutil
import threading
from pathlib import Path
import fscryptography

TEST_DIR = Path("cifrado_prueba")
SOURCE = TEST_DIR / "memory_test.bin"
ENCRYPTED = TEST_DIR / "memory_test.bin.enc"
DECRYPTED = TEST_DIR / "memory_test.bin.dec"

process = psutil.Process(os.getpid())


def measure_peak(operation):
    baseline = process.memory_info().rss
    peak = [baseline]
    stop = threading.Event()

    def monitor():
        while not stop.is_set():
            current = process.memory_info().rss
            peak[0] = max(peak[0], current)
            stop.wait(0.005)

    monitor_thread = threading.Thread(target=monitor)
    monitor_thread.start()

    try:
        operation()
    finally:
        stop.set()
        monitor_thread.join()

    peak_mb = peak[0] / (1024 ** 2)
    baseline_mb = baseline / (1024 ** 2)
    difference_mb = (peak[0] - baseline) / (1024 ** 2)

    print(f"Memoria inicial: {baseline_mb:.2f} MB")
    print(f"Pico de memoria: {peak_mb:.2f} MB")
    print(f"Aumento máximo: {difference_mb:.2f} MB")


secret_key = fscryptography.key.generate()
manager = fscryptography.Manager(key=secret_key)

print("ARCHIVO:", SOURCE.stat().st_size / (1024 ** 2), "MiB")

print("\nCIFRADO")
measure_peak(lambda: manager.encrypt(SOURCE, ENCRYPTED))

print("\nDESCIFRADO")
measure_peak(lambda: manager.decrypt(ENCRYPTED, DECRYPTED))

print("\nTamaños:")
print("Original:", SOURCE.stat().st_size)
print("Descifrado:", DECRYPTED.stat().st_size)

assert SOURCE.stat().st_size == DECRYPTED.stat().st_size

print("\nPrueba terminada.")

