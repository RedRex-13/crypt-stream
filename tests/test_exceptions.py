
import pytest

from crypt_stream.exceptions import (
    CryptStreamError,
    InvalidKeyError,
    InvalidFileError,
    AuthenticationError,
    DestinationExistsError,
)


def test_exception_hierarchy():
    assert issubclass(InvalidKeyError, CryptStreamError)
    assert issubclass(InvalidFileError, CryptStreamError)
    assert issubclass(AuthenticationError, InvalidFileError)
    assert issubclass(DestinationExistsError, CryptStreamError)


def test_invalid_key_error_is_value_error():
    assert issubclass(InvalidKeyError, ValueError)


def test_destination_exists_error_is_file_exists_error():
    assert issubclass(DestinationExistsError, FileExistsError)


def test_exceptions_can_be_raised():
    with pytest.raises(InvalidKeyError):
        raise InvalidKeyError("Clave inválida")

    with pytest.raises(AuthenticationError):
        raise AuthenticationError("Autenticación fallida")
