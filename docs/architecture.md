# Arquitectura de crypt-stream

## 1. Objetivo

`crypt_stream` es una biblioteca Python diseñada para cifrar y descifrar archivos mediante streaming autenticado.

La arquitectura separa tres responsabilidades:

- Gestión de claves.
- Gestión de archivos y operaciones in-place.
- Procesamiento criptográfico de bajo nivel.

El objetivo es mantener un consumo de memoria acotado y evitar que una operación fallida sustituya el archivo original por un resultado incompleto.

## 2. Estructura del proyecto

```text
src/
└── crypt_stream/
    ├── __init__.py
    ├── backend.py
    ├── exceptions.py
    ├── key.py
    └── manager.py
```

### `key.py`

Responsable de las operaciones relacionadas con las claves:

- Generación de claves aleatorias.
- Codificación Base64.
- Decodificación Base64.
- Validación de claves.

### `backend.py`

Contiene la implementación criptográfica de bajo nivel basada en SecretStream de libsodium mediante PyNaCl.

Se encarga del procesamiento de los datos cifrados y descifrados.

### `manager.py`

Coordina las operaciones de archivos.

Responsabilidades:

- Mantener el estado del gestor.
- Gestionar el ciclo de vida de la clave.
- Proporcionar la interfaz `manager.file`.
- Validar los archivos de entrada.
- Gestionar bloqueos.
- Crear y limpiar archivos temporales.
- Comprobar cambios concurrentes.
- Sustituir el archivo original cuando la operación termina correctamente.

### `exceptions.py`

Contiene las excepciones utilizadas por la biblioteca para comunicar errores.

### `__init__.py`

Define la interfaz de importación pública del paquete.

## 3. Flujo de uso

La interfaz pública habitual es:

```python
import crypt_stream

secret_key = crypt_stream.key.generate()

with crypt_stream.Manager(key=secret_key) as manager:
    manager.file.encrypt("documento.pdf")
    manager.file.decrypt("documento.pdf")
```

El usuario trabaja siempre con la misma ruta.

La biblioteca gestiona internamente los archivos temporales y la sustitución.

## 4. Flujo de cifrado

El flujo general de cifrado es:

1. Recibir la ruta del archivo.
2. Comprobar que el gestor está abierto.
3. Validar que la ruta apunta a un archivo regular y no a un enlace simbólico.
4. Adquirir el bloqueo exclusivo.
5. Registrar la información del archivo original.
6. Crear un archivo temporal en el mismo directorio.
7. Leer el archivo original por bloques.
8. Cifrar los bloques mediante SecretStream.
9. Escribir el resultado en el temporal.
10. Comprobar que el archivo original no ha cambiado.
11. Conservar los permisos correspondientes.
12. Sustituir el archivo original mediante `os.replace()`.
13. Limpiar los recursos temporales.

El resultado cifrado ocupa la misma ruta que el archivo original.

## 5. Flujo de descifrado

El flujo de descifrado sigue una estructura equivalente:

1. Recibir la ruta del archivo cifrado.
2. Comprobar que el gestor está abierto.
3. Validar el archivo.
4. Adquirir el bloqueo exclusivo.
5. Registrar la información del archivo original.
6. Crear un archivo temporal en el mismo directorio.
7. Leer los datos cifrados por bloques.
8. Verificar y descifrar cada segmento.
9. Comprobar la finalización autenticada del flujo.
10. Comprobar que el archivo original no ha cambiado.
11. Conservar los permisos correspondientes.
12. Sustituir el archivo cifrado mediante `os.replace()`.
13. Limpiar los recursos temporales.

Si la autenticación falla, el resultado temporal no sustituye al archivo cifrado.

## 6. Sustitución in-place

Las operaciones públicas son:

```python
manager.file.encrypt(path)
manager.file.decrypt(path)
```

Ambas delegan internamente en:

```python
_manager._transform_in_place(path, encrypt=True)
_manager._transform_in_place(path, encrypt=False)
```

`_transform_in_place` es un detalle interno de implementación, no una operación pública independiente.

No se proporcionan métodos públicos para cifrar un archivo de origen hacia otro destino.

Tampoco se generan automáticamente archivos con extensión `.enc`.

## 7. Archivos temporales

Los temporales se crean en el mismo directorio que el archivo original.

Esto permite utilizar `os.replace()` dentro del mismo sistema de archivos, evitando depender de movimientos entre volúmenes distintos.

El temporal:

- Se utiliza exclusivamente durante la operación.
- No es una copia permanente del original.
- Se elimina cuando termina la operación.
- No sustituye al original hasta que el procesamiento ha finalizado correctamente.

La sustitución no equivale a un borrado físico seguro del contenido anterior.

## 8. Bloqueos y concurrencia

La biblioteca utiliza un mecanismo de bloqueo exclusivo para coordinar operaciones sobre un archivo.

Se utilizan mecanismos específicos según la plataforma:

- `fcntl` en sistemas POSIX.
- `msvcrt` en Windows.

El bloqueo permite evitar que dos operaciones cooperantes modifiquen simultáneamente el mismo archivo.

Además, se registra información del archivo antes del procesamiento y se vuelve a comprobar antes de sustituirlo.

Esta comprobación permite detectar modificaciones concurrentes que no estén coordinadas mediante el bloqueo de la biblioteca.

No constituye una protección absoluta frente a cualquier modificación externa o comportamiento del sistema de archivos.

## 9. Detección de cambios

Antes de procesar el archivo se registra una firma basada en atributos del sistema de archivos, incluyendo:

- Dispositivo.
- Número de inodo.
- Tamaño.
- Fecha de modificación.
- Fecha de cambio de metadatos.
- Modo de permisos.

Antes de la sustitución se comprueba que la firma continúa siendo compatible con el estado inicial.

Si se detecta un cambio, la operación falla y no sustituye el archivo modificado.

## 10. Gestión de memoria

El procesamiento se realiza por bloques para evitar cargar archivos completos en memoria.

El gestor mantiene una copia mutable de la clave y la sobrescribe con ceros al cerrarse.

Sin embargo, Python y las bibliotecas nativas pueden crear otras copias internas.

Por tanto, no se puede garantizar el borrado absoluto de todos los rastros de la clave de la memoria del proceso.

## 11. Portabilidad

La arquitectura utiliza Python, PyNaCl y mecanismos de bloqueo específicos para cada plataforma.

Las plataformas objetivo son:

- GNU/Linux.
- Windows.
- macOS.
- Termux en Android.

Cada plataforma debe validarse mediante pruebas específicas.

## 12. Límites de la arquitectura

La biblioteca opera sobre archivos individuales.

No implementa:

- Cifrado de nombres de archivo.
- Cifrado de rutas.
- Cifrado recursivo de directorios.
- Gestión automática de copias de seguridad.
- Almacenamiento seguro de claves.
- Borrado físico garantizado de los datos originales.
