"""Interfaz de alto nivel para cifrar y descifrar archivos."""

from pathlib import Path

from .backend import SecretStreamBackend


class FileManager:
    """Gestiona las operaciones de cifrado y descifrado de archivos."""

    def __init__(self, manager):
        self._manager = manager

    def encrypt(self, path: str | Path) -> Path:
        """Cifra un archivo y genera un archivo con extensión .enc."""
        source = Path(path)
        destination = Path(str(source) + ".enc")
        self._manager._ensure_open()
        backend = SecretStreamBackend()
        backend.encrypt_file(source, destination, bytes(self._manager._key))

        return destination

    def decrypt(self, path: str | Path) -> Path:
        """Descifra un archivo .enc y recupera su nombre original."""
        source = Path(path)

        if source.suffix != ".enc":
            raise ValueError("El archivo debe tener extensión .enc")

        destination = source.with_suffix("")
        self._manager._ensure_open()
        backend = SecretStreamBackend()
        backend.decrypt_file(source, destination, bytes(self._manager._key))
        return destination


class Manager:
    """Gestiona las operaciones criptográficas."""

    def __init__(self, key: bytes):
        if not isinstance(key, bytes):
            raise TypeError("La clave debe ser de tipo bytes")

        if len(key) != 32:
            raise ValueError("La clave debe tener exactamente 32 bytes")

        self._key = bytearray(key)
        self.file = FileManager(self)
        self._closed = False

    def encrypt(self, source: str | Path, destination: str | Path) -> None:
        """Cifra un archivo indicando el destino manualmente."""
        backend = SecretStreamBackend()
        self._ensure_open()
        backend.encrypt_file(source, destination, bytes(self._key))

    def decrypt(self, source: str | Path, destination: str | Path) -> None:
        """Descifra un archivo indicando el destino manualmente."""
        backend = SecretStreamBackend()
        self._ensure_open()
        backend.decrypt_file(source, destination, bytes(self._key))

    def close(self) -> None:
        """Cierra el gestor e invalida su clave."""
        if self._closed:
            return

        for i in range(len(self._key)):
            self._key[i] = 0

        self._closed = True

    def _ensure_open(self) -> None:
        """Comprueba que el gestor continúa abierto."""
        if self._closed:
            raise RuntimeError("El gestor criptográfico está cerrado")