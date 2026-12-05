
from pathlib import Path
from nacl.bindings import crypto_secretstream_xchacha20poly1305_keygen

from backend import SecretStreamBackend

key = crypto_secretstream_xchacha20poly1305_keygen()

backend = SecretStreamBackend()

backend.encrypt_file(
    "original.txt",
    "original.enc",
    key,
)

backend.decrypt_file(
    "original.enc",
    "recuperado.txt",
    key,
)

original = Path("original.txt").read_bytes()
recovered = Path("recuperado.txt").read_bytes()

assert original == recovered

print("Cifrado y descifrado correctos")
