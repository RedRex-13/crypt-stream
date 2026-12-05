"""Interfaz de alto nivel para cifrar y descifrar archivos."""

from pathlib import Path

from .backend import SecretStreamBackend

class Manager:
    """Gestiona las operaciones de cifrado y descifrado."""

    def __init__(self, key: bytes):
        if not isinstance(key, bytes):
            raise TypeError("La clave debe ser de tipo bytes")

        if len(key) != 32:
            raise ValueError("La clave debe tener exactamente 32 bytes")

        self._key = key

    def encrypt(self, source: str | Path, destination: str | Path) -> None:
        """Cifra un archivo."""
        backend = SecretStreamBackend()
        backend.encrypt_file(source, destination, self._key)

    def decrypt(self, source: str | Path, destination: str | Path) -> None:
        """Descifra un archivo."""
        backend = SecretStreamBackend()
        backend.decrypt_file(source, destination, self._key)
