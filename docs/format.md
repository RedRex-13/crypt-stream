# Formato de archivo de crypt-stream

## 1. Introducción

Los archivos cifrados por `crypt_stream` utilizan un formato binario propio basado en XChaCha20-Poly1305 SecretStream de libsodium.

El formato permite procesar datos en bloques y verificar su autenticidad durante el descifrado.

El cambio de nombre del paquete de `fscryptography` a `crypt_stream` no modifica por sí mismo el formato binario.

## 2. Identificación

El formato actual utiliza:

| Campo | Valor |
|---|---|
| Identificador | `FSCR` |
| Versión | `1` |
| Construcción criptográfica | XChaCha20-Poly1305 SecretStream |
| Tamaño de cabecera SecretStream | 24 bytes |
| Tamaño de segmento de datos | 64 KiB |

El identificador `FSCR` forma parte del formato binario. No representa el nombre actual del paquete Python.

## 3. Estructura general

El archivo cifrado contiene:

1. Identificador del formato.
2. Información de versión.
3. Cabecera de SecretStream.
4. Segmentos cifrados y autenticados.
5. Marcador autenticado de finalización.

La cabecera de SecretStream contiene la información necesaria para inicializar el flujo criptográfico de descifrado.

Los segmentos contienen los datos cifrados y la información de autenticación correspondiente.

## 4. Procesamiento por bloques

Los datos se procesan en bloques de 64 KiB.

El tamaño de bloque permite procesar archivos grandes sin tener que cargarlos completamente en memoria.

Cada segmento se procesa mediante las funciones de SecretStream de libsodium.

## 5. Autenticación e integridad

SecretStream proporciona autenticación de los segmentos.

Durante el descifrado se verifica la autenticidad de los datos recibidos.

La operación también comprueba que el flujo termina correctamente mediante su marcador final autenticado.

Un archivo truncado, alterado o descifrado con una clave incorrecta debe producir un error.

El resultado parcial no se utiliza para sustituir el archivo original.

## 6. Datos adicionales

El formato contempla la validación del final del flujo.

Los datos adicionales después del marcador final no deben aceptarse como parte de un archivo válido.

Esto permite detectar archivos que contienen contenido añadido después de una secuencia cifrada completa.

## 7. Datos asociados

La implementación puede utilizar datos asociados (Associated Data, AD) para vincular información del formato con la autenticación criptográfica.

Los datos asociados no se cifran como contenido, pero participan en la verificación de autenticidad.

La estructura exacta y los valores utilizados deben mantenerse sincronizados con la implementación de `backend.py`.

## 8. Compatibilidad

La versión actual del formato es la versión `1`.

Cambiar el nombre del paquete, la distribución de PyPI o la estructura de los módulos Python no requiere cambiar el formato binario.

Cualquier modificación incompatible del formato debe introducir una nueva versión y conservar una estrategia explícita de compatibilidad.

## 9. Limitaciones

El formato no oculta necesariamente:

- El tamaño aproximado del archivo.
- La existencia de un archivo cifrado.
- El nombre del archivo.
- La ruta del archivo.
- La estructura de directorios.

El formato cifra el contenido del archivo, no sus metadatos externos del sistema de archivos.

## 10. Recomendaciones de evolución

Para futuras versiones:

- No reutilizar identificadores de versión para formatos incompatibles.
- Documentar cualquier cambio en la estructura binaria.
- Mantener pruebas de compatibilidad.
- Comprobar explícitamente archivos truncados y datos adicionales.
- Evitar cambios que impidan recuperar archivos cifrados con versiones anteriores, salvo que exista una decisión deliberada de incompatibilidad.
