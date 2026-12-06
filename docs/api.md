# API de fscryptography

## 1. Introducción

Este documento describe las funciones y clases públicas de fscryptography.

La biblioteca permite generar claves, codificarlas en Base64, cifrar archivos, descifrarlos y gestionar el ciclo de vida de las claves.

## 2. Importación

```python
import fscryptography
```

También es posible importar directamente el módulo de claves:

```python
from fscryptography import key
```

## 3. Generación de claves

### `key.generate()`

Genera una clave criptográfica aleatoria de 32 bytes.

```python
secret_key = fscryptography.key.generate()
```

**Retorno:** `bytes`.

## 4. Codificación y decodificación de claves

### `key.encode(secret_key)`

Codifica una clave binaria en Base64.

```python
encoded_key = fscryptography.key.encode(secret_key)
```

**Parámetro:** clave de 32 bytes (`bytes`).

**Retorno:** cadena Base64 (`str`).

### `key.decode(encoded_key)`

Decodifica una cadena Base64 y devuelve la clave binaria.

```python
recovered_key = fscryptography.key.decode(encoded_key)
```

**Parámetro:** cadena Base64 (`str`).

**Retorno:** clave de 32 bytes (`bytes`).

## 5. Clase `Manager`

### `Manager(key)`

Crea un gestor de operaciones criptográficas.

```python
secret_key = fscryptography.key.generate()
manager = fscryptography.Manager(key=secret_key)
```

La clave debe ser de tipo `bytes` y tener exactamente 32 bytes.

### `manager.file.encrypt(path)`

Cifra un archivo y añade la extensión `.enc` al nombre del archivo de destino.

```python
encrypted = manager.file.encrypt(path="documento.pdf")
```

El archivo original se conserva.

**Parámetro:** ruta del archivo original (`str` o `Path`).

**Retorno:** objeto `Path` con la ruta del archivo cifrado.

### `manager.file.decrypt(path)`

Descifra un archivo con extensión `.enc` y elimina esa extensión de la ruta de destino.

```python
decrypted = manager.file.decrypt(path=encrypted)
```

El archivo cifrado se conserva.

**Parámetro:** ruta del archivo cifrado (`str` o `Path`).

**Retorno:** objeto `Path` con la ruta del archivo recuperado.

Este método requiere que el archivo de entrada tenga la extensión `.enc`.

### `manager.encrypt(source, destination)`

Cifra un archivo utilizando una ruta de destino especificada por el usuario.

```python
manager.encrypt(
    "documento.pdf",
    "documento_cifrado.dat"
)
```

**Parámetros:**
- `source`: ruta del archivo original.
- `destination`: ruta donde se guardará el archivo cifrado.

### `manager.decrypt(source, destination)`

Descifra un archivo utilizando una ruta de destino especificada por el usuario.

```python
manager.decrypt(
    "documento_cifrado.dat",
    "documento_recuperado.pdf"
)
```

**Parámetros:**
- `source`: ruta del archivo cifrado.
- `destination`: ruta donde se guardará el archivo recuperado.

Ambos métodos permiten elegir las rutas de origen y destino. No devuelven una ruta; las operaciones escriben el resultado en el destino indicado.

### `manager.close()`

Cierra el gestor y sobrescribe con ceros su copia mutable de la clave.

```python
manager.close()
```

Después de cerrar el gestor no se pueden realizar nuevas operaciones con él.

Se recomienda utilizar `try/finally` para garantizar el cierre:

```python
manager = fscryptography.Manager(key=secret_key)

try:
    encrypted = manager.file.encrypt(path="documento.pdf")
    decrypted = manager.file.decrypt(path=encrypted)
finally:
    manager.close()
```

## 6. Excepciones y errores

La biblioteca puede generar excepciones cuando:

- La clave tiene un tipo incorrecto.
- La clave tiene un tamaño incorrecto.
- La cadena Base64 no es válida.
- El archivo de origen no existe o no puede abrirse.
- El formato del archivo cifrado no es compatible.
- El archivo está incompleto o ha sido alterado.
- La clave utilizada no es la correcta.
- Se intenta operar con un gestor cerrado.
- El origen y el destino representan la misma ruta.

Los errores se comunican mediante excepciones de Python.

## 7. Tipos de datos principales

| Elemento | Tipo |
|---|---|
| Clave generada | `bytes` |
| Clave codificada | `str` |
| Clave decodificada | `bytes` |
| Gestor | `Manager` |
| Rutas | `str` o `Path` |
| Resultado de `manager.file.encrypt()` | `Path` |
| Resultado de `manager.file.decrypt()` | `Path` |

## 8. Consideraciones de uso

- El gestor debe cerrarse cuando ya no se necesite.
- La conservación y protección de las claves es responsabilidad del usuario.
- La biblioteca cifra el contenido de los archivos, no sus nombres ni las rutas.
- Los métodos de archivo procesan los datos por bloques, evitando cargar el archivo completo en memoria.
- La escritura utiliza un archivo temporal y sustituye el destino al finalizar correctamente.
- La sobrescritura de la copia mutable de la clave no garantiza eliminar todas las copias que puedan existir en memoria.

## 9. Componentes de bajo nivel

El módulo `backend` contiene la implementación criptográfica basada en SecretStream de libsodium.

La clase `SecretStreamBackend` está expuesta en el paquete, pero la interfaz recomendada para el uso habitual es `Manager`.

La API de bajo nivel puede cambiar durante el desarrollo.
