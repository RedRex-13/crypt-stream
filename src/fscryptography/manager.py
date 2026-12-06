"""Interfaz de alto nivel para cifrar y descifrar archivos."""
import os
import stat
import fcntl
import tempfile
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
        self._ensure_open()
        backend = SecretStreamBackend()
        backend.encrypt_file(source, destination, bytes(self._key))

    def decrypt(self, source: str | Path, destination: str | Path) -> None:
        """Descifra un archivo indicando el destino manualmente."""
        self._ensure_open()
        backend = SecretStreamBackend()
        backend.decrypt_file(source, destination, bytes(self._key))

    def encrypt_in_place(self, path: str | Path) -> Path:
        """Cifra un archivo y sustituye el original."""
        return self._transform_in_place(path, encrypt=True)

    def decrypt_in_place(self, path: str | Path) -> Path:
        """Descifra un archivo y sustituye el original."""
        return self._transform_in_place(path, encrypt=False)



    def _transform_in_place(
        self,
        path: str | Path,
        *,
        encrypt: bool,
    ) -> Path:
        """Transforma un archivo con bloqueo exclusivo del directorio."""
        self._ensure_open()

        target = Path(path)

        # Bloqueo exclusivo del directorio en Ubuntu.
        directory_fd = os.open(
            target.parent,
            os.O_RDONLY | getattr(os, "O_DIRECTORY", 0),
        )

        temp_path = None

        try:
            fcntl.flock(directory_fd, fcntl.LOCK_EX)

            info = target.lstat()

            if not stat.S_ISREG(info.st_mode):
                raise ValueError(
                    "La ruta debe apuntar a un archivo normal, "
                    "no a un enlace simbólico"
                )

            original_signature = (
                info.st_dev,
                info.st_ino,
                info.st_size,
                info.st_mtime_ns,
                info.st_ctime_ns,
                stat.S_IMODE(info.st_mode),
            )

            original_mode = stat.S_IMODE(info.st_mode)

            fd, temp_name = tempfile.mkstemp(
                dir=target.parent,
                prefix=f".{target.name}.",
                suffix=".tmp",
            )
            os.close(fd)
            temp_path = Path(temp_name)

            backend = SecretStreamBackend()
            key = bytes(self._key)

            if encrypt:
                backend.encrypt_file(target, temp_path, key)
            else:
                backend.decrypt_file(target, temp_path, key)

            # Comprobar que el original no ha cambiado.
            current_info = target.lstat()

            if not stat.S_ISREG(current_info.st_mode):
                raise RuntimeError(
                    "El archivo original ha dejado de ser un archivo normal"
                )

            current_signature = (
                current_info.st_dev,
                current_info.st_ino,
                current_info.st_size,
                current_info.st_mtime_ns,
                current_info.st_ctime_ns,
                stat.S_IMODE(current_info.st_mode),
            )

            if current_signature != original_signature:
                raise RuntimeError(
                    "El archivo original ha cambiado durante la operación. "
                    "No se ha sustituido."
                )

            os.chmod(temp_path, original_mode)

            os.replace(temp_path, target)
            temp_path = None

            return target

        finally:
            try:
                if temp_path is not None:
                    temp_path.unlink(missing_ok=True)
            finally:
                try:
                    fcntl.flock(directory_fd, fcntl.LOCK_UN)
                finally:
                    os.close(directory_fd)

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
