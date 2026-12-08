
"""Interfaz de alto nivel para cifrar y descifrar archivos."""

import os
import stat
import tempfile
import time

from contextlib import contextmanager
from pathlib import Path

from .backend import SecretStreamBackend
from . import key as key_utils

# ============================================================
# BLOQUEO MULTIPLATAFORMA
# ============================================================

if os.name == "nt":
    import msvcrt as _msvcrt
    _fcntl = None
else:
    import fcntl as _fcntl
    _msvcrt = None


_IS_WINDOWS = os.name == "nt"


@contextmanager
def _exclusive_file_lock(lock_path: Path):
    """
    Adquiere un bloqueo exclusivo entre procesos.

    Linux/macOS:
        Utiliza fcntl.flock.

    Windows:
        Utiliza msvcrt.locking sobre el primer byte.

    El archivo de bloqueo permanece en el directorio
    después de liberar el bloqueo.
    """

    flags = os.O_CREAT | os.O_RDWR
    flags |= getattr(os, "O_BINARY", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0)

    fd = os.open(lock_path, flags, 0o600)

    locked = False

    try:
        info = os.fstat(fd)

        if not stat.S_ISREG(info.st_mode):
            raise ValueError(
                "El archivo de bloqueo no es un archivo normal"
            )

        if info.st_size == 0:
            os.write(fd, b"\0")
            os.fsync(fd)

        if _IS_WINDOWS:
            # Windows necesita bloquear una región de un byte.
            while True:
                os.lseek(fd, 0, os.SEEK_SET)

                try:
                    _msvcrt.locking(
                        fd,
                        _msvcrt.LK_NBLCK,
                        1,
                    )
                    locked = True
                    break

                except OSError:
                    # Esperar mientras otro proceso tenga el bloqueo.
                    time.sleep(0.1)

        else:
            _fcntl.flock(fd, _fcntl.LOCK_EX)
            locked = True

        yield

    finally:
        try:
            if locked:
                if _IS_WINDOWS:
                    os.lseek(fd, 0, os.SEEK_SET)

                    _msvcrt.locking(
                        fd,
                        _msvcrt.LK_UNLCK,
                        1,
                    )
                else:
                    _fcntl.flock(fd, _fcntl.LOCK_UN)

        finally:
            os.close(fd)


# ============================================================
# FILE MANAGER
# ============================================================

class FileManager:
    """Gestiona las operaciones de cifrado y descifrado."""

    def __init__(self, manager):
        self._manager = manager

    def encrypt(self, path: str | Path) -> Path:
        """Cifra un archivo y genera un archivo con extensión .enc."""

        source = Path(path)
        destination = Path(str(source) + ".enc")

        self._manager._ensure_open()

        backend = SecretStreamBackend()

        backend.encrypt_file(
            source,
            destination,
            bytes(self._manager._key),
        )

        return destination

    def decrypt(self, path: str | Path) -> Path:
        """Descifra un archivo .enc y recupera su nombre original."""

        source = Path(path)

        if source.suffix != ".enc":
            raise ValueError(
                "El archivo debe tener extensión .enc"
            )

        destination = source.with_suffix("")

        self._manager._ensure_open()

        backend = SecretStreamBackend()

        backend.decrypt_file(
            source,
            destination,
            bytes(self._manager._key),
        )

        return destination


# ============================================================
# MANAGER
# ============================================================

class Manager:
    """Gestiona las operaciones criptográficas."""

    def __init__(self, key: bytes | str):
        if isinstance(key, str):
            key_bytes = key_utils.decode(key)
        elif isinstance(key, bytes):
            key_bytes = key
        else:
            raise TypeError("La clave debe ser de tipo bytes o str en Base64")

        if len(key_bytes) != 32:
            raise ValueError("La clave debe tener exactamente 32 bytes")

        self._key = bytearray(key_bytes)
        self.file = FileManager(self)
        self._closed = False

    # --------------------------------------------------------
    # CIFRADO Y DESCIFRADO NORMAL
    # --------------------------------------------------------

    def encrypt(
        self,
        source: str | Path,
        destination: str | Path,
    ) -> None:
        """Cifra un archivo indicando el destino manualmente."""

        self._ensure_open()

        backend = SecretStreamBackend()

        backend.encrypt_file(
            source,
            destination,
            bytes(self._key),
        )

    def decrypt(
        self,
        source: str | Path,
        destination: str | Path,
    ) -> None:
        """Descifra un archivo indicando el destino manualmente."""

        self._ensure_open()

        backend = SecretStreamBackend()

        backend.decrypt_file(
            source,
            destination,
            bytes(self._key),
        )

    # --------------------------------------------------------
    # OPERACIONES IN-PLACE
    # --------------------------------------------------------

    def encrypt_in_place(self, path: str | Path) -> Path:
        """Cifra un archivo y sustituye el original."""

        return self._transform_in_place(
            path,
            encrypt=True,
        )

    def decrypt_in_place(self, path: str | Path) -> Path:
        """Descifra un archivo y sustituye el original."""

        return self._transform_in_place(
            path,
            encrypt=False,
        )

    # --------------------------------------------------------
    # TRANSFORMACIÓN CON BLOQUEO
    # --------------------------------------------------------


    def _transform_in_place(
        self,
        path: str | Path,
        *,
        encrypt: bool,
    ) -> Path:
        """
        Transforma un archivo de forma segura.

        Utiliza un archivo auxiliar de bloqueo para evitar
        transformaciones simultáneas del mismo archivo.

        La transformación se realiza dentro de un directorio
        temporal privado. El archivo original solo se sustituye
        después de completar y verificar la operación.
        """

        self._ensure_open()

        target = Path(path)
        lock_path = target.parent / f".{target.name}.lock"

        with _exclusive_file_lock(lock_path):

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

            # Directorio privado para evitar colisiones con el
            # archivo temporal interno que crea el backend.
            with tempfile.TemporaryDirectory(
                dir=target.parent,
                prefix=f".{target.name}.",
            ) as temp_dir:

                transformed_path = (
                    Path(temp_dir) / "transformed.tmp"
                )

                backend = SecretStreamBackend()
                key = bytes(self._key)

                if encrypt:
                    backend.encrypt_file(
                        target,
                        transformed_path,
                        key,
                    )
                else:
                    backend.decrypt_file(
                        target,
                        transformed_path,
                        key,
                    )

                # Comprobar que el original no ha cambiado.
                current_info = target.lstat()

                if not stat.S_ISREG(current_info.st_mode):
                    raise RuntimeError(
                        "El archivo original ha dejado de ser "
                        "un archivo normal"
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
                        "El archivo original ha cambiado durante "
                        "la operación. No se ha sustituido."
                    )

                # Conservar los permisos originales.
                os.chmod(
                    transformed_path,
                    original_mode,
                )

                # Sustituir el original únicamente después
                # de completar y verificar la transformación.
                os.replace(
                    transformed_path,
                    target,
                )

            return target

    # --------------------------------------------------------
    # CIERRE Y GESTIÓN DE CLAVES
    # --------------------------------------------------------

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
            raise RuntimeError(
                "El gestor criptográfico está cerrado"
            )

    def __enter__(self):
        self._ensure_open()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
