# crypt-stream

Biblioteca Python para cifrar y descifrar archivos mediante streaming AEAD, utilizando **XChaCha20-Poly1305 SecretStream** de libsodium a través de PyNaCl.

Procesa archivos por bloques, con consumo de memoria acotado y sin cargar el archivo completo en memoria.

## Características

- Cifrado y descifrado de archivos por bloques.
- Operaciones directamente sobre el archivo original (in-place).
- Sustitución segura mediante archivos temporales.
- Claves criptográficas aleatorias de 32 bytes.
- Codificación y decodificación de claves en Base64.
- Autenticación e integridad de los datos cifrados.
- Detección de archivos alterados, incompletos o incompatibles.
- Comprobación de cambios concurrentes en el archivo.
- Bloqueo exclusivo durante las operaciones cooperantes.

## Instalación

La distribución se llama `crypt-stream` y el paquete Python se importa como `crypt_stream`.

Para instalar la versión de desarrollo desde el repositorio:

```bash
python -m pip install .
```

Para instalar en modo editable:

```bash
python -m pip install -e .
```

## Uso básico

### Generar una clave

```python
import crypt_stream

secret_key = crypt_stream.key.generate()
```

Las claves tienen 32 bytes y se generan mediante un generador criptográficamente seguro.

### Cifrar y descifrar un archivo

```python
import crypt_stream

secret_key = crypt_stream.key.generate()

with crypt_stream.Manager(key=secret_key) as manager:
    manager.file.encrypt("documento.pdf")

    # El archivo continúa en la misma ruta.
    manager.file.decrypt("documento.pdf")
```

El cifrado y el descifrado sustituyen el contenido del mismo archivo.

No se genera automáticamente un archivo `.enc` ni se conserva una copia permanente del original.

### Funcionamiento de las operaciones

Cada operación:

1. Comprueba que el gestor continúa abierto.
2. Valida la ruta y el archivo.
3. Adquiere un bloqueo exclusivo.
4. Prepara el resultado en un archivo temporal del mismo directorio.
5. Procesa los datos por bloques.
6. Comprueba que el archivo original no haya cambiado durante la operación.
7. Sustituye el archivo original mediante `os.replace()` únicamente si todo termina correctamente.

Si ocurre un error, el archivo original permanece sin sustituir y el temporal se limpia.

## Gestión de claves

### Codificar una clave

```python
import crypt_stream

secret_key = crypt_stream.key.generate()

encoded_key = crypt_stream.key.encode(secret_key)
```

### Recuperar una clave

```python
recovered_key = crypt_stream.key.decode(encoded_key)
```

Base64 es una codificación, no un mecanismo de cifrado. Cualquier persona que obtenga el texto codificado puede recuperar la clave.

Las claves deben almacenarse de forma segura e independiente de los archivos cifrados.

## Gestión del ciclo de vida

`Manager` mantiene una copia mutable de la clave mediante `bytearray`.

Al cerrar el gestor, se sobrescribe esa copia con ceros:

```python
manager.close()
```

Se recomienda utilizar el gestor de contexto `with`, que cierra automáticamente el gestor al salir del bloque.

La sobrescritura no garantiza eliminar todas las copias de la clave que puedan existir en memoria de Python o de las bibliotecas nativas.

## Formato de archivo

Los archivos cifrados utilizan un formato binario propio compuesto por:

| Campo | Descripción |
|---|---|
| Identificador | Identifica el formato |
| Versión | Identifica la versión del formato |
| Cabecera | Cabecera criptográfica de SecretStream |
| Segmentos | Bloques cifrados y autenticados |
| Marcador final | Indica la finalización autenticada del flujo |

El formato actual utiliza XChaCha20-Poly1305 SecretStream.

Para más información, consulta [docs/format.md](docs/format.md).

## Seguridad e integridad

Durante el descifrado se comprueba:

- La validez del identificador y la versión.
- La autenticidad de los segmentos.
- La presencia del marcador de finalización.
- La ausencia de datos adicionales después del final.

Si el archivo está alterado, incompleto o se utiliza una clave incorrecta, la operación falla.

El archivo cifrado original no se sustituye por un resultado parcial.

### Limitaciones

La biblioteca cifra el contenido, pero no oculta:

- Nombres de archivos.
- Rutas.
- Estructura de directorios.
- Tamaño aproximado del contenido.
- Información estructural del formato.

La sustitución mediante `os.replace()` no garantiza el borrado físico irrecuperable de los datos anteriores. Los sistemas de archivos, SSD, snapshots y mecanismos copy-on-write pueden conservar copias.

Se recomienda utilizar cifrado completo del disco cuando también sea necesario proteger los datos almacenados.

## Requisitos

- Python 3.10 o superior.
- PyNaCl 1.5.0 o superior.
- libsodium, proporcionado mediante PyNaCl.

### Dependencias de benchmarking

Los ejemplos de medición de memoria necesitan `psutil`.

Instalación:

```bash
python -m pip install -e ".[benchmark]"
```

## Desarrollo y pruebas

Para ejecutar las pruebas automatizadas:

```bash
pytest -q
```

## Compatibilidad de plataformas

La biblioteca utiliza Python y PyNaCl como interfaz para libsodium.

Las plataformas objetivo son:

- GNU/Linux.
- Windows.
- macOS.
- Termux en Android.

La compatibilidad definitiva debe validarse mediante pruebas en cada plataforma y entorno.

La biblioteca cifra archivos individuales. No cifra nombres ni directorios de forma recursiva.

## Documentación técnica

- [API pública](docs/api.md)
- [Arquitectura](docs/architecture.md)
- [Formato de archivo](docs/format.md)
- [Seguridad](docs/security.md)

## Licencia

MIT. Consulta el archivo `LICENSE`.
