# API pública de crypt-stream

## 1. Introducción

`crypt_stream` es una biblioteca Python para cifrar y descifrar archivos mediante procesamiento por bloques (streaming), utilizando XChaCha20-Poly1305 SecretStream.

La API pública está diseñada alrededor de tres elementos:

- `key`: generación y representación de claves.
- `Manager`: gestión del ciclo de vida de las operaciones.
- `manager.file`: cifrado y descifrado de archivos in-place.

## 2. Importación

```python
import crypt_stream
```

También es posible importar directamente las clases:

```python
from crypt_stream import Manager, key
```

## 3. Gestión de claves

### `key.generate()`

Genera una clave criptográfica aleatoria de 32 bytes.

```python
secret_key = crypt_stream.key.generate()
```

Retorno: `bytes`.

### `key.encode(secret_key)`

Codifica una clave binaria en Base64.

```python
encoded_key = crypt_stream.key.encode(secret_key)
```

Parámetro: clave binaria de 32 bytes.

Retorno: `str`.

### `key.decode(encoded_key)`

Decodifica una cadena Base64 y devuelve la clave binaria.

```python
secret_key = crypt_stream.key.decode(encoded_key)
```

Parámetro: cadena Base64.

Retorno: `bytes`.

Base64 no proporciona confidencialidad ni protección criptográfica.

## 4. Clase `Manager`

### `Manager(key)`

Crea un gestor de operaciones criptográficas.

```python
secret_key = crypt_stream.key.generate()

manager = crypt_stream.Manager(key=secret_key)
```

La clave puede proporcionarse como:

- `bytes` de exactamente 32 bytes.
- Cadena Base64 válida que represente una clave de 32 bytes.

El gestor mantiene una copia mutable de la clave.

### `manager.file.encrypt(path)`

Cifra un archivo y sustituye su contenido en la misma ruta.

```python
with crypt_stream.Manager(key=secret_key) as manager:
    result = manager.file.encrypt("documento.pdf")
```

Parámetro:

- `path`: ruta del archivo que se desea cifrar (`str` o `Path`).

Retorno:

- `Path`: ruta del mismo archivo.

El nombre y la ubicación del archivo se mantienen.

No se genera un archivo `.enc`.

### `manager.file.decrypt(path)`

Descifra un archivo cifrado y sustituye su contenido en la misma ruta.

```python
with crypt_stream.Manager(key=secret_key) as manager:
    result = manager.file.decrypt("documento.pdf")
```

Parámetro:

- `path`: ruta del archivo cifrado (`str` o `Path`).

Retorno:

- `Path`: ruta del mismo archivo.

El nombre y la ubicación del archivo se mantienen.

Si la clave es incorrecta o falla la autenticación, el archivo cifrado original permanece intacto.

## 5. Escritura y sustitución

Las operaciones utilizan un archivo temporal en el mismo directorio que el archivo original.

El proceso general es:

1. Validación de la ruta.
2. Adquisición del bloqueo.
3. Registro del estado inicial del archivo.
4. Procesamiento criptográfico hacia un archivo temporal.
5. Comprobación de que el archivo original no haya cambiado.
6. Sustitución mediante `os.replace()`.

Si ocurre un error antes de la sustitución, el archivo original no se reemplaza.

Los temporales se eliminan al terminar la operación.

## 6. Gestión del gestor

### `manager.close()`

Cierra el gestor y sobrescribe con ceros su copia mutable de la clave.

```python
manager.close()
```

Después de cerrar el gestor no se pueden realizar nuevas operaciones.

Se recomienda utilizar un gestor de contexto:

```python
with crypt_stream.Manager(key=secret_key) as manager:
    manager.file.encrypt("documento.pdf")
    manager.file.decrypt("documento.pdf")
```

El gestor se cierra automáticamente al salir del bloque.

## 7. Excepciones y errores

Las operaciones pueden generar excepciones cuando:

- La clave tiene un tipo incorrecto.
- La clave tiene una longitud incorrecta.
- La cadena Base64 no es válida.
- El archivo no existe.
- La ruta no apunta a un archivo normal.
- El archivo es un enlace simbólico.
- El archivo cifrado tiene un formato incompatible.
- El archivo está incompleto o ha sido alterado.
- La clave utilizada no es la correcta.
- Se intenta operar con un gestor cerrado.
- El archivo cambia durante la operación.
- No se puede adquirir el bloqueo o acceder al archivo.

Los errores se comunican mediante excepciones de Python.

La clase concreta depende del tipo de error.

## 8. Tipos de datos principales

| Elemento | Tipo |
|---|---|
| Clave generada | `bytes` |
| Clave codificada | `str` |
| Clave decodificada | `bytes` |
| Gestor | `Manager` |
| Ruta de entrada | `str` o `Path` |
| Resultado de cifrado | `Path` |
| Resultado de descifrado | `Path` |

## 9. Consideraciones de uso

- El gestor debe cerrarse cuando ya no se necesite.
- La conservación y protección de las claves es responsabilidad del usuario.
- La biblioteca cifra el contenido, no los nombres ni las rutas.
- Las operaciones procesan los datos por bloques.
- Los archivos temporales son internos y no constituyen copias permanentes.
- La sustitución atómica depende de las garantías del sistema de archivos.
- La sobrescritura de la copia mutable de la clave no garantiza eliminar todas las copias existentes en memoria.

## 10. Componentes internos

El módulo `backend` contiene la implementación criptográfica basada en SecretStream de libsodium.

La clase `SecretStreamBackend` es un componente de bajo nivel.

La interfaz recomendada para el uso habitual es:

```python
manager.file.encrypt(path)
manager.file.decrypt(path)
```

Los detalles internos del backend no forman parte de la interfaz de alto nivel estable.
