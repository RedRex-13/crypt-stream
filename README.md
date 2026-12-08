# crypt-stream

Biblioteca Python para cifrar y descifrar archivos mediante **cifrado autenticado en streaming (AEAD)**. Utiliza **XChaCha20-Poly1305 SecretStream** de libsodium a través de PyNaCl.

Los archivos se procesan por bloques de 64 KiB. La biblioteca no necesita cargar el archivo completo en memoria y ofrece operaciones *in-place*: el resultado sustituye al contenido del archivo en la misma ruta.

> **Estado del proyecto:** versión 0.1.0. La biblioteca ofrece cifrado autenticado de archivos, pero no es una solución de cifrado completo del disco, de ocultación de metadatos ni de borrado seguro. Lee las limitaciones de seguridad antes de utilizarla con información importante.

## Contenido

- [Características](#características)
- [Instalación](#instalación)
- [Inicio rápido](#inicio-rápido)
- [Gestión de claves](#gestión-de-claves)
- [Cómo funcionan las operaciones](#cómo-funcionan-las-operaciones)
- [Formato de los archivos cifrados](#formato-de-los-archivos-cifrados)
- [Seguridad y limitaciones](#seguridad-y-limitaciones)
- [Requisitos y compatibilidad](#requisitos-y-compatibilidad)
- [Desarrollo, pruebas y benchmarks](#desarrollo-pruebas-y-benchmarks)
- [Documentación técnica](#documentación-técnica)
- [Enlaces del proyecto](#enlaces-del-proyecto)
- [Licencia](#licencia)

## Características

- Cifrado y descifrado autenticado mediante XChaCha20-Poly1305 SecretStream.
- Procesamiento por bloques de 64 KiB, con consumo de memoria acotado.
- Operaciones *in-place*: conserva la ruta y el nombre del archivo.
- Claves aleatorias de 32 bytes generadas con el generador criptográfico seguro de Python.
- Codificación y decodificación de claves en Base64.
- Detección de claves incorrectas, segmentos alterados y archivos truncados.
- Comprobación del marcador final autenticado y rechazo de datos añadidos al final.
- Preparación del resultado en un directorio temporal antes de sustituir el archivo.
- Comprobación de cambios detectables en el archivo de origen durante la operación.
- Bloqueo exclusivo para coordinar operaciones que utilicen el mismo mecanismo de bloqueo.
- Rechazo de enlaces simbólicos como archivos de entrada.

## Instalación

### Desde PyPI

La distribución de PyPI se llama `crypt-stream` y el módulo de Python se importa como `crypt_stream`.

```bash
python -m pip install crypt-stream
```

En sistemas que gestionan el Python del sistema (por ejemplo, Debian y Ubuntu), se recomienda instalar el paquete dentro de un entorno virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install crypt-stream
```

### Desde el repositorio

Clona el repositorio y ejecuta desde su directorio raíz:

```bash
git clone https://github.com/RedRex-13/crypt-stream.git
cd crypt-stream
python -m pip install .
```

Para trabajar sobre el código fuente sin reinstalar después de cada cambio:

```bash
python -m pip install -e .
```

## Inicio rápido

### 1. Generar una clave

```python
import crypt_stream

secret_key = crypt_stream.key.generate()
```

La clave generada es de 32 bytes. **Debes conservarla de forma segura antes de cifrar**: si se pierde, la biblioteca no puede recuperar el contenido.

### 2. Cifrar un archivo en su misma ruta

```python
import crypt_stream

secret_key = crypt_stream.key.generate()

with crypt_stream.Manager(key=secret_key) as manager:
    manager.file.encrypt("documento.pdf")
```

El archivo `documento.pdf` queda sustituido por su contenido cifrado. No se crea automáticamente un archivo `.enc` ni se conserva una copia permanente del original mediante la API *in-place*.

### 3. Descifrarlo posteriormente

Utiliza exactamente la misma clave:

```python
import crypt_stream

# Recupera secret_key desde el almacenamiento seguro donde la guardaste.
with crypt_stream.Manager(key=secret_key) as manager:
    manager.file.decrypt("documento.pdf")
```

El contenido descifrado vuelve a quedar en la ruta `documento.pdf`.

> **Importante:** no pruebes el cifrado por primera vez con tu única copia de un archivo importante. Comprueba primero el ciclo completo de cifrado y descifrado con archivos de prueba y conserva una copia de seguridad independiente.

## Gestión de claves

### Codificar una clave en Base64

```python
import crypt_stream

secret_key = crypt_stream.key.generate()
encoded_key = crypt_stream.key.encode(secret_key)
```

### Recuperar la clave

```python
recovered_key = crypt_stream.key.decode(encoded_key)
```

`Manager` también acepta directamente una clave representada como cadena Base64:

```python
with crypt_stream.Manager(key=encoded_key) as manager:
    manager.file.encrypt("documento.pdf")
```

### Reglas importantes para las claves

- Base64 **no cifra** la clave. Solo la representa como texto. Quien obtenga esa cadena puede recuperar la clave original.
- No guardes la clave junto al archivo cifrado ni la incluyas en el código fuente, repositorios, registros o capturas de pantalla.
- Guarda una copia de recuperación en un gestor de secretos o en otro medio protegido y separado de los archivos cifrados.
- No compartas la clave por el mismo canal que el archivo cifrado.
- No utilices una contraseña directamente como clave. Esta versión no ofrece derivación de claves desde contraseñas.
- La biblioteca no dispone de recuperación de claves perdidas ni de un mecanismo integrado de custodia de claves.

### Ciclo de vida de `Manager`

`Manager` mantiene una copia mutable de la clave. Al llamar a `close()`, esa copia concreta se sobrescribe con ceros:

```python
manager.close()
```

Es preferible utilizar el gestor de contexto `with`, que cierra el gestor automáticamente incluso si ocurre una excepción:

```python
with crypt_stream.Manager(key=secret_key) as manager:
    manager.file.encrypt("documento.pdf")
```

Esta sobrescritura **no garantiza** eliminar todas las copias de la clave que puedan existir en la memoria de Python, PyNaCl, libsodium, el intérprete o el sistema operativo.

## Cómo funcionan las operaciones

La API pública habitual es:

- `manager.file.encrypt(path)`: cifra y sustituye el archivo indicado.
- `manager.file.decrypt(path)`: descifra y sustituye el archivo indicado.

Ambos métodos devuelven un objeto `pathlib.Path` correspondiente a la misma ruta procesada.

De forma simplificada, cada operación:

1. Comprueba que el gestor sigue abierto.
2. Valida la ruta y comprueba que apunta a un archivo regular, no a un enlace simbólico.
3. Adquiere un bloqueo exclusivo asociado al archivo.
4. Registra atributos del archivo para detectar determinados cambios concurrentes.
5. Crea un directorio temporal en el mismo directorio que el archivo.
6. Procesa los datos por bloques y escribe el resultado temporal.
7. Comprueba que los atributos registrados del archivo original no han cambiado.
8. Conserva los bits de permisos del archivo original en el resultado.
9. Sustituye el archivo mediante `os.replace()` solo después de completar correctamente la transformación.
10. Limpia el directorio temporal al finalizar.

Si se produce un error antes de la sustitución, el archivo original no se reemplaza por un resultado parcial. Los bloqueos coordinan operaciones que cooperan con este mecanismo; no impiden que cualquier otro programa modifique el archivo.

La sustitución atómica depende de las garantías del sistema de archivos. No equivale a una garantía de persistencia frente a cualquier fallo de hardware, corte eléctrico o corrupción del almacenamiento.

## Formato de los archivos cifrados

La versión actual del formato utiliza una estructura binaria propia:

| Campo | Descripción |
|---|---|
| Identificador | Los bytes ASCII `FSCR` |
| Versión | Un byte que identifica la versión del formato (actualmente `1`) |
| Cabecera | Cabecera generada por SecretStream |
| Segmentos | Bloques cifrados y autenticados |
| Segmento final | Marcador autenticado que señala el final del flujo |

El prefijo formado por el identificador y la versión se utiliza como dato asociado (AD): participa en la autenticación, pero no se cifra. La cabecera criptográfica tampoco es secreta y no permite descifrar el contenido sin la clave.

Durante el descifrado se comprueba la estructura del formato, la autenticidad de los segmentos, la presencia del marcador final y la ausencia de datos adicionales después de este. Un archivo truncado, alterado, incompatible o procesado con una clave incorrecta debe producir un error y no sustituir el original por un resultado parcial.

Los detalles de implementación y evolución del formato se describen en `docs/format.md`.

## Seguridad y limitaciones

### Qué protege

La biblioteca cifra el contenido del archivo y autentica los segmentos cifrados. Su objetivo es que quien no disponga de la clave no pueda recuperar el contenido y que las modificaciones detectables durante el descifrado provoquen un error.

La seguridad depende de la implementación, de libsodium/PyNaCl, de la protección de la clave y del entorno donde se ejecuta el programa.

### Qué no protege ni oculta

El cifrado del contenido **no cifra automáticamente los metadatos externos ni los rastros creados por otras aplicaciones**.

En particular, la biblioteca no oculta ni administra:

- Nombres y extensiones de archivo.
- Rutas y nombres de directorios.
- Estructura de directorios.
- Tamaño aproximado del archivo y su existencia.
- Permisos, fechas y otros metadatos del sistema de archivos.
- Información estructural pública del formato cifrado.
- Miniaturas, vistas previas o cachés que el sistema operativo o una aplicación haya generado previamente.
- Copias en papelera, sincronización en la nube, copias de seguridad, archivos temporales de otras aplicaciones o snapshots.

#### Miniaturas y vistas previas

En algunos entornos de escritorio, el gestor de archivos genera miniaturas de imágenes y vídeos y las conserva en una caché. Si la miniatura se creó antes del cifrado, puede seguir mostrándose aunque el contenido del archivo ya esté cifrado y no pueda abrirse como imagen.

`crypt-stream` no genera, busca, elimina ni invalida esas miniaturas o cachés. Tampoco puede garantizar que otras aplicaciones no hayan guardado vistas previas o copias del contenido.

Si necesitas proteger también las miniaturas y los rastros del sistema, debes gestionar las cachés y las aplicaciones por separado o utilizar cifrado de almacenamiento adecuado. Borrar una caché conocida puede eliminar algunas vistas previas, pero no demuestra que no existan otras copias.

#### Archivos temporales y sustitución *in-place*

La operación utiliza un archivo temporal antes de sustituir el original:

- Durante el cifrado, el archivo original en claro permanece en su ruta hasta que se completa la sustitución.
- Durante el descifrado, el archivo temporal contiene el contenido en claro antes de sustituir el archivo cifrado.
- El directorio temporal se crea junto al archivo de destino y se elimina al finalizar la operación.
- La sustitución mediante `os.replace()` no garantiza el borrado físico irrecuperable de los bloques anteriores.

Los sistemas de archivos con journaling o copy-on-write, SSD, snapshots, mecanismos de recuperación, copias de seguridad y servicios de sincronización pueden conservar versiones o bloques anteriores. Por tanto, **el cifrado *in-place* no es un método de borrado seguro**.

La implementación crea además un archivo de bloqueo oculto junto al archivo procesado para coordinar operaciones cooperantes. No debe confundirse ese archivo auxiliar con el contenido cifrado.

### Modelo de amenazas y límites

Esta biblioteca está diseñada para proteger la confidencialidad e integridad del contenido de archivos frente a quien no tiene la clave. No protege frente a:

- Un sistema operativo comprometido o malware con permisos suficientes.
- Un atacante que obtenga la clave o la capture mientras está en uso.
- Un usuario o proceso que tenga permisos para leer el archivo después de descifrarlo.
- Copias del contenido, miniaturas, cachés, snapshots o respaldos creados fuera del control de la biblioteca.
- La exposición de nombres, rutas, tamaños y otros metadatos no cifrados.
- La recuperación de bloques antiguos del dispositivo de almacenamiento.
- Fallos o modificaciones maliciosas del propio entorno de ejecución.

### Recomendaciones

1. Protege la clave y conserva una copia de recuperación independiente.
2. Prueba primero con archivos no importantes y verifica que puedes descifrarlos.
3. Mantén copias de seguridad cifradas y separadas.
4. Usa permisos adecuados en el directorio donde se realiza la operación.
5. Evita directorios compartidos o controlados por usuarios no confiables.
6. Mantén Python, PyNaCl y libsodium actualizados.
7. Si necesitas proteger nombres, directorios, miniaturas, cachés y otros datos en reposo, utiliza cifrado completo del disco o un contenedor cifrado que cubra esos elementos.
8. No describas la sustitución *in-place* como borrado seguro ni como garantía de que no quedan copias.

**La biblioteca no debe considerarse auditada criptográficamente por utilizar libsodium.** La versión 0.1.0 no sustituye una auditoría independiente ni una evaluación de seguridad del entorno de despliegue.

## Requisitos y compatibilidad

- Python 3.10 o superior.
- PyNaCl 1.5.0 o superior.
- libsodium, utilizada a través de PyNaCl.

El proyecto está escrito en Python y contempla GNU/Linux, Windows, macOS y Termux. La disponibilidad de Python, PyNaCl, libsodium y los mecanismos de bloqueo puede variar según la plataforma y la versión. No se debe interpretar la lista de plataformas objetivo como una certificación o garantía de compatibilidad para todas las configuraciones.

La biblioteca trabaja con archivos individuales. No cifra nombres de archivo, directorios ni árboles de directorios de forma recursiva.

## Desarrollo, pruebas y benchmarks

Clona el repositorio e instala las dependencias del proyecto:

```bash
python -m pip install -e .
```

Ejecuta la suite de pruebas:

```bash
pytest -q
```

Las demostraciones de benchmarking utilizan la dependencia opcional `psutil`. Instálala con:

```bash
python -m pip install -e ".[benchmark]"
```

Los scripts de demostración se encuentran en `demos/`. Los benchmarks son herramientas de medición, no auditorías de seguridad ni garantías de rendimiento en todos los equipos.

## Documentación técnica

- **API pública:** clases, funciones, parámetros y excepciones.
- **Arquitectura:** módulos y flujo interno de las operaciones.
- **Formato de archivo:** estructura binaria y compatibilidad.
- **Seguridad:** objetivos, gestión de claves, modelo de amenazas y limitaciones.

## Enlaces del proyecto

- [Repositorio en GitHub](https://github.com/RedRex-13/crypt-stream)
- [Paquete en PyPI](https://pypi.org/project/crypt-stream/)
- [Seguimiento de errores](https://github.com/RedRex-13/crypt-stream/issues)

## Licencia

Este proyecto se distribuye bajo la licencia MIT. Consulta el archivo `LICENSE`.
