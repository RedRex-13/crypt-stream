# Arquitectura de fscryptography

## 1. Introducción

fscryptography es una biblioteca Python para cifrar y descifrar archivos mediante procesamiento por bloques (streaming).

Su implementación utiliza XChaCha20-Poly1305 SecretStream, proporcionado por libsodium a través de PyNaCl.

La arquitectura separa la gestión de claves, la interfaz pública y las operaciones criptográficas.

## 2. Organización interna

El paquete se divide en tres módulos principales:

### key.py

Responsable de:

- Generar claves criptográficas aleatorias.
- Codificar claves binarias en Base64.
- Decodificar claves Base64.
- Validar el tipo y tamaño de las claves.

### manager.py

Proporciona la interfaz de alto nivel:

- Manager: administra las operaciones criptográficas.
- FileManager: ofrece operaciones que generan automáticamente la extensión `.enc`.
- Control del ciclo de vida de la clave.
- Validación del estado del gestor.

### backend.py

Implementa las operaciones criptográficas:

- Inicialización de SecretStream.
- Cifrado y descifrado de segmentos.
- Lectura y escritura por bloques.
- Validación del formato.
- Verificación de autenticidad.
- Gestión de archivos temporales.
- Sustitución del destino mediante `os.replace()`.

## 3. Flujo de cifrado

1. El usuario proporciona una clave y un archivo de origen.
2. Manager comprueba que continúa abierto.
3. FileManager o Manager solicita la operación al backend.
4. El backend inicializa SecretStream.
5. Se escribe el identificador, la versión y la cabecera.
6. El archivo se procesa por bloques de 64 KiB.
7. Cada segmento se cifra y autentica.
8. Se añade el marcador final autenticado.
9. El resultado temporal sustituye al destino cuando la operación termina correctamente.

## 4. Flujo de descifrado

1. Se comprueba el identificador y la versión.
2. Se lee la cabecera criptográfica.
3. Se inicializa SecretStream con la clave proporcionada.
4. Se leen y autentican los segmentos.
5. Se comprueba la presencia de TAG_FINAL.
6. Se rechazan los datos posteriores al marcador final.
7. El archivo temporal sustituye al destino únicamente si el proceso termina correctamente.

## 5. Procesamiento por bloques

El backend utiliza bloques de 64 KiB.

Este diseño evita cargar el archivo completo en memoria y permite procesar archivos grandes con un consumo de memoria acotado.

## 6. Gestión de claves

Las claves tienen un tamaño de 32 bytes.

Se pueden representar mediante Base64 para facilitar su transporte y almacenamiento.

Manager conserva una copia mutable de la clave y sobrescribe esa copia con ceros al ejecutar close().

Python no garantiza la eliminación física de todas las copias temporales de una clave.

## 7. Seguridad e integridad

SecretStream proporciona autenticación e integridad de los segmentos cifrados.

El backend comprueba la estructura del archivo y el marcador final autenticado.

Los archivos incompletos o alterados no deben presentarse como resultados válidos.

## 8. Escritura temporal y atomicidad

Los resultados se preparan en archivos temporales ubicados en el directorio de destino.

Cuando la operación termina correctamente, se utiliza os.replace() para sustituir el destino.

Si ocurre un error, el archivo temporal se elimina.

La atomicidad depende de las garantías del sistema de archivos.

## 9. Dependencias

- Python 3.10 o superior.
- PyNaCl.
- libsodium.

## 10. Límites de la arquitectura

La biblioteca cifra el contenido de los archivos, no sus nombres ni la estructura de directorios.

La gestión, conservación y recuperación de claves corresponde al usuario.

La compatibilidad debe validarse individualmente en cada plataforma.
