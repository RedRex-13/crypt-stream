
"""Excepciones públicas de fscryptography."""


class FsCryptographyError(Exception):
    """Excepción base de la biblioteca."""


class InvalidKeyError(FsCryptographyError, ValueError):
    """La clave criptográfica no es válida."""


class InvalidFileError(FsCryptographyError):
    """El archivo no tiene un formato válido o está corrupto."""


class AuthenticationError(InvalidFileError):
    """Ha fallado la autenticación criptográfica."""


class DestinationExistsError(FsCryptographyError, FileExistsError):
    """El archivo de destino ya existe."""
