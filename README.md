# fscryptography

Biblioteca Python para cifrar y descifrar archivos mediante streaming AEAD, utilizando **XChaCha20-Poly1305 SecretStream** de libsodium a través de PyNaCl.

Permite procesar archivos por bloques, sin necesidad de cargar el archivo completo en memoria.

## Características

- Cifrado y descifrado de archivos por bloques.
- Consumo de memoria acotado, independientemente del tamaño del archivo.
- Claves criptográficas aleatorias de 32 bytes.
- Codificación y decodificación de claves en Base64.
- Autenticación e integridad de los datos cifrados.
- Detección de archivos alterados, incompletos o incompatibles.
- Escritura segura mediante archivos temporales.

## Instalación

```bash
pip install fscryptography
```

## Uso básico

### Generar una clave

```python
import fscryptography

secret_key = fscryptography.key.generate()
```

### Cifrar un archivo

```python
manager = fscryptography.Manager(key=secret_key)

manager.encrypt(
    "documento.pdf",
    "documento.pdf.enc"
)
```

### Descifrar un archivo

```python
manager.decrypt(
    "documento.pdf.enc",
    "documento_recuperado.pdf"
)
```

## Persistencia de claves

Las claves se pueden almacenar en Base64 para facilitar su transporte y almacenamiento.

```python
import fscryptography

# Codificar
encoded_key = fscryptography.key.encode(secret_key)

# Decodificar
recovered_key = fscryptography.key.decode(encoded_key)
```

La clave recuperada es de tipo `bytes` y puede utilizarse directamente con `Manager`.

**Importante:** protege las claves como secretos. Si pierdes la clave original, no podrás recuperar los archivos cifrados con ella.

## Formato de archivo

Los archivos cifrados utilizan un formato propio con:

- Identificador: `FSCR`.
- Versión del formato.
- Cabecera de SecretStream.
- Segmentos cifrados y autenticados.
- Marcador de finalización autenticado.

El formato permite detectar modificaciones, truncamientos y datos adicionales.

## Dependencias

- Python 3.10 o superior.
- PyNaCl 1.5.0 o superior.

## Desarrollo y pruebas

Para ejecutar las pruebas automatizadas:

```bash
pytest -v
```

## Seguridad

Esta biblioteca utiliza XChaCha20-Poly1305 SecretStream para proporcionar confidencialidad e integridad autenticada.

El cifrado protege el contenido de los archivos, no sus nombres ni la estructura de directorios.

## Licencia

Consultar el archivo de licencia del proyecto.
