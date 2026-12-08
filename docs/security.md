
# Seguridad de crypt-stream

## 1. Objetivo

`crypt_stream` proporciona cifrado autenticado de archivos mediante streaming.

Utiliza XChaCha20-Poly1305 SecretStream de libsodium a través de PyNaCl.

El objetivo es proteger la confidencialidad e integridad del contenido de los archivos.

La biblioteca no sustituye un sistema completo de gestión de secretos ni el cifrado del almacenamiento.

## 2. Construcción criptográfica

La implementación utiliza SecretStream con XChaCha20-Poly1305.

Esta construcción proporciona:

- Confidencialidad de los datos.
- Autenticación de los segmentos.
- Detección de modificaciones.
- Detección de segmentos incompletos.
- Verificación de la finalización del flujo.

La seguridad depende también de la generación, conservación y utilización correcta de las claves.

## 3. Generación de claves

Las claves se generan mediante un generador criptográficamente seguro.

La longitud de clave utilizada es de 32 bytes.

```python
import crypt_stream

secret_key = crypt_stream.key.generate()
```

No se deben utilizar contraseñas directamente como claves.

Si se desea derivar una clave a partir de una contraseña, debe utilizarse un mecanismo de derivación de claves adecuado. Esa funcionalidad debe implementarse y documentarse de forma explícita antes de formar parte de la API.

## 4. Almacenamiento de claves

La clave es necesaria para recuperar el contenido cifrado.

Debe almacenarse de forma segura e independiente de los archivos cifrados.

No se recomienda:

- Guardar claves junto a los archivos cifrados.
- Incluir claves en el código fuente.
- Subir claves a repositorios públicos.
- Compartir claves mediante canales inseguros.
- Imprimir claves en registros o mensajes de error.

La codificación Base64 no protege una clave.

```python
encoded_key = crypt_stream.key.encode(secret_key)
```

Cualquier persona que obtenga el texto Base64 puede recuperar la clave mediante decodificación.

## 5. Autenticación e integridad

El descifrado verifica la autenticidad de los segmentos.

Si se detecta una clave incorrecta, una modificación de los datos o un flujo incompleto, la operación debe fallar.

La biblioteca no debe entregar un archivo parcialmente descifrado como si fuera un resultado válido.

El marcador de finalización autenticado es necesario para considerar completo el flujo.

## 6. Sustitución de archivos

Las operaciones públicas son:

```python
manager.file.encrypt(path)
manager.file.decrypt(path)
```

Ambas sustituyen el contenido del mismo archivo.

Para evitar reemplazar el original con un resultado parcial, la biblioteca utiliza un archivo temporal.

La sustitución se realiza mediante `os.replace()` después de completar correctamente el procesamiento y las comprobaciones correspondientes.

Si la operación falla antes de la sustitución, el archivo original no se reemplaza.

Durante una operación, el archivo temporal puede contener datos en claro o cifrados, dependiendo de si se está cifrando o descifrando.

Por este motivo, el directorio temporal debe estar en un sistema de archivos con permisos y controles de acceso adecuados.

## 7. Límites de la sustitución

La sustitución mediante `os.replace()` no garantiza un borrado físico irrecuperable de los datos anteriores.

Pueden existir copias o rastros en:

- SSD.
- Sistemas de archivos con copy-on-write.
- Snapshots.
- Copias de seguridad.
- Cachés del sistema.
- Sistemas de journaling.
- Dispositivos de almacenamiento que reasignan bloques.

Por tanto, no debe describirse el cifrado in-place como un mecanismo de borrado seguro.

## 8. Bloqueos y modificaciones concurrentes

La biblioteca utiliza bloqueos para coordinar operaciones cooperantes sobre un mismo archivo.

También comprueba determinados atributos del archivo antes de sustituirlo.

Estas comprobaciones ayudan a detectar modificaciones concurrentes.

No garantizan protección absoluta frente a procesos externos que no respeten el bloqueo, modificaciones maliciosas o todas las condiciones de carrera posibles del sistema operativo.

## 9. Rutas y enlaces simbólicos

La implementación valida las rutas antes de operar.

Los enlaces simbólicos no se aceptan como archivos de entrada válidos.

La biblioteca está diseñada para trabajar con archivos regulares.

El usuario debe evitar operar sobre archivos en directorios controlados por terceros o en ubicaciones donde otros procesos puedan sustituir las rutas de forma maliciosa.

## 10. Gestión de memoria

El gestor conserva una copia mutable de la clave.

Al cerrar el gestor, esa copia se sobrescribe con ceros.

```python
with crypt_stream.Manager(key=secret_key) as manager:
    manager.file.encrypt("documento.pdf")
```

Esta medida reduce el tiempo durante el cual permanece disponible esa copia concreta.

Sin embargo, no garantiza que todas las copias de la clave hayan desaparecido de la memoria.

Python, PyNaCl, libsodium y el propio entorno de ejecución pueden mantener otras copias.

## 11. Metadatos no protegidos

La biblioteca cifra el contenido de los archivos.

No cifra automáticamente:

- Nombres de archivo.
- Rutas.
- Nombres de directorios.
- Estructura de directorios.
- Permisos del sistema de archivos.
- Fechas y otros metadatos externos.
- Tamaño aproximado del archivo.

Si es necesario proteger también estos datos, debe utilizarse una solución adicional.

## 12. Gestión de errores

Ante errores de autenticación, truncamiento, formato incompatible o problemas de acceso, la operación debe fallar.

El archivo original no debe sustituirse por un resultado incompleto.

Los errores no deben incluir claves ni contenido sensible del archivo.

## 13. Modelo de amenazas

La biblioteca está orientada a proteger la confidencialidad e integridad del contenido frente a quien no dispone de la clave.

No pretende proteger frente a:

- Malware ejecutado con permisos suficientes.
- Un sistema operativo comprometido.
- Acceso a la clave.
- Captura de la clave mientras se utiliza.
- Modificaciones maliciosas de la implementación.
- Acceso físico al dispositivo sin protección adicional.
- Recuperación de bloques antiguos del almacenamiento.
- Exposición de nombres, rutas y otros metadatos.

## 14. Buenas prácticas

Se recomienda:

1. Generar claves mediante `key.generate()`.
2. Almacenar las claves de forma segura.
3. No compartir claves junto con archivos cifrados.
4. Mantener copias de seguridad protegidas.
5. Utilizar sistemas de archivos con permisos adecuados.
6. Mantener Python, PyNaCl y libsodium actualizados.
7. No interrumpir deliberadamente las operaciones.
8. Probar la recuperación de archivos antes de utilizar la biblioteca con datos importantes.
9. No asumir que la sustitución in-place equivale a un borrado físico seguro.
10. Mantener copias de seguridad independientes cuando los datos sean importantes.

## 15. Alcance de las garantías

Las garantías descritas dependen de la implementación, de las bibliotecas criptográficas utilizadas y del comportamiento del sistema operativo y del sistema de archivos.

La biblioteca no debe considerarse auditada criptográficamente por el mero hecho de utilizar libsodium.

Antes de utilizarla para proteger información crítica, se recomienda realizar una revisión independiente de seguridad y pruebas en las plataformas objetivo.
