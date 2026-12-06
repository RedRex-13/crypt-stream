import time
import threading
import psutil
import os
from fscryptography import key, Manager

SOURCE = "prueba_original_5gb.bin"
DESTINATION = "prueba_original_5gb.enc"

secret_key = key.generate()

with open("benchmark_5gb.key", "w") as f:
    f.write(key.encode(secret_key))

manager = Manager(key=secret_key)

process = psutil.Process(os.getpid())
peak_memory = [process.memory_info().rss / (1024 ** 2)]
running = True

def monitor():
    while running:
        memory = process.memory_info().rss / (1024 ** 2)
        peak_memory[0] = max(peak_memory[0], memory)
        time.sleep(0.01)

thread = threading.Thread(target=monitor)
thread.start()

initial_memory = process.memory_info().rss / (1024 ** 2)
start = time.perf_counter()

try:
    manager.encrypt(SOURCE, DESTINATION)
    elapsed = time.perf_counter() - start
finally:
    running = False
    thread.join()
    manager.close()

print("\n--- RESULTADOS DEL CIFRADO ---")
print(f"Tiempo: {elapsed:.2f} segundos")
print(f"Memoria inicial: {initial_memory:.2f} MB")
print(f"Pico de memoria: {peak_memory[0]:.2f} MB")
print(f"Aumento máximo: {peak_memory[0] - initial_memory:.2f} MB")
print(f"Tamaño cifrado: {os.path.getsize(DESTINATION) / (1024**3):.3f} GiB")
