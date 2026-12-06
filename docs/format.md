# Formato de archivos cifrados

## 1. Introducción

fscryptography utiliza un formato binario propio para almacenar archivos cifrados mediante XChaCha20-Poly1305 SecretStream.

El formato permite identificar la versión, inicializar el flujo criptográfico y verificar la integridad del contenido.

## 2. Estructura general

El archivo cifrado está compuesto por:

| Campo | Tamaño | Descripción |
|---|---:|---|
| Identificador | 4 bytes | Secuencia `FSCR` |
| Versión | 1 byte | Versión del formato |
| Cabecera | 24 bytes | Cabecera de SecretStream |
| Segmentos | Variable | Contenido cifrado y autenticado |

Los tamaños de la cabecera y del identificador corresponden a la implementación actual.

## 3. Identificador y versión

El identificador está formado por los bytes:

`FSCR`

La versión actual del formato es `1`.

Estos campos permiten reconocer archivos compatibles y rechazar formatos desconocidos.

## 4. Cabecera criptográfica

Después del identificador y la versión se almacena la cabecera generada por SecretStream.

Esta cabecera contiene los datos necesarios para inicializar el flujo durante el descifrado.

No sustituye a la clave secreta y no permite descifrar el contenido por sí sola.

## 5. Segmentos cifrados

El contenido se procesa en bloques de hasta 64 KiB.

Cada segmento se cifra y autentica mediante SecretStream.

El tamaño de cada segmento cifrado incluye los datos originales y la sobrecarga de autenticación.

Los segmentos se almacenan consecutivamente.

## 6. Datos asociados

El backend utiliza como datos asociados (AD) el prefijo del archivo:

`FSCR` + versión.

Estos datos se autentican junto con cada segmento, pero no se cifran.

## 7. Marcador final

El último segmento utiliza `TAG_FINAL`.

Este marcador permite comprobar que el flujo terminó correctamente.

Durante el descifrado:

- Se exige recibir el marcador final.
- Se rechazan archivos que terminan antes de recibirlo.
- Se rechazan datos adicionales después del marcador final.

Los archivos vacíos también contienen un segmento final autenticado.

## 8. Compatibilidad y evolución

La versión actual del formato es `1`.

Cualquier cambio incompatible en la estructura deberá introducir una nueva versión.

Las versiones desconocidas deben rechazarse para evitar interpretar incorrectamente los datos.

## 9. Consideraciones

El formato no cifra:

- Nombres de archivos.
- Rutas.
- Estructura de directorios.
- Metadatos externos al contenido cifrado.

La cabecera y el prefijo son información estructural pública del formato.
