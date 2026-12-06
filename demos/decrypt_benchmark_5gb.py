from fscryptography import key, Manager
import time
import os

with open("benchmark_5gb.key", "r") as f:
    secret_key = key.decode(f.read().strip())

manager = Manager(key=secret_key)

start = time.perf_counter()

try:
    manager.decrypt(
        "prueba_original_5gb.enc",
        "prueba_original_5gb_restaurado.bin"
    )
    elapsed = time.perf_counter() - start
finally:
    manager.close()

print("\n--- RESULTADOS DEL DESCIFRADO ---")
print(f"Tiempo: {elapsed:.2f} segundos")
print(
    f"Tamaño restaurado: "
    f"{os.path.getsize('prueba_original_5gb_restaurado.bin') / (1024**3):.3f} GiB"
)
