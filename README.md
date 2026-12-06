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

**Estado actual:** el paquete todavía no está publicado en PyPI bajo esta versión. El nombre `fscryptography` está pendiente de coordinación con el mantenedor del proyecto original.

Para instalar la versión de desarrollo desde la raíz del repositorio:

```bash
pip install .

```

## Uso básico

### Generar una clave

```python
import fscryptography

secret_key = fscryptography.key.generate()
```
### Cifrar y descifrar un archivo

```python
manager = fscryptography.Manager(key=secret_key)

try:
    # Genera documento.pdf.enc
    encrypted = manager.file.encrypt(path="documento.pdf")

    # Recupera documento.pdf
    decrypted = manager.file.decrypt(path=encrypted)

finally:
    manager.close() 
```
## Uso con rutas personalizadas

También es posible especificar manualmente las rutas de origen y destino:

```python
manager = fscryptography.Manager(key=secret_key)

try:
    manager.encrypt(
        "documento.pdf",
        "documento_cifrado.dat"
    )

    manager.decrypt(
        "documento_cifrado.dat",
        "documento_recuperado.pdf"
    )

finally:
    manager.close()
```

## Persistencia de claves

Las claves se pueden codificar en Base64 para facilitar su transporte y almacenamiento.

Base64 es un mecanismo de codificación, no de cifrado. Cualquier persona que obtenga el texto codificado puede recuperar la clave original.

```python
import fscryptography

# Codificar la clave
encoded_key = fscryptography.key.encode(secret_key)

# Decodificar la clave
recovered_key = fscryptography.key.decode(encoded_key)
```

## Formato de archivo

Los archivos cifrados utilizan un formato propio compuesto por:

| Campo | Descripción |
|---|---|
| Identificador | `FSCR`, identifica el formato |
| Versión | Identifica la versión del formato |
| Cabecera | Cabecera utilizada por SecretStream |
| Segmentos | Bloques de datos cifrados y autenticados |
| Marcador final | Indica la finalización autenticada del archivo |

### Integridad y autenticación

La biblioteca utiliza XChaCha20-Poly1305 SecretStream para autenticar cada segmento cifrado.

Durante el descifrado se comprueba:

- La validez del identificador y la versión.
- La autenticidad de los segmentos.
- La presencia del marcador de finalización.
- La ausencia de datos adicionales después del final.

Si el archivo está alterado, incompleto o se utiliza una clave incorrecta, la operación falla y genera una excepción.

Los resultados incompletos no se presentan como archivos descifrados válidos.

## Escritura segura y atomicidad

Las operaciones de cifrado y descifrado utilizan archivos temporales para preparar los resultados.

El archivo de destino solo se sustituye cuando la operación termina correctamente, mediante `os.replace()`.

Esto permite:

- Evitar presentar resultados parciales como archivos completos.
- Limpiar los archivos temporales cuando ocurre un error.
- Mantener el archivo de origen intacto durante la operación.
- Reducir el riesgo de corrupción del destino ante un fallo durante el procesamiento.

La sustitución atómica depende de las garantías del sistema de archivos y de que el archivo temporal y el destino estén en el mismo sistema de archivos.

**Nota:** la atomicidad de la sustitución no garantiza por sí sola la persistencia física de los datos ante cualquier fallo de hardware o pérdida de energía.

## Gestión de claves en memoria

`Manager` mantiene una copia mutable de la clave mediante `bytearray`.

Al ejecutar:

```python
manager.close()
```

## Requisitos y dependencias

### Biblioteca

- Python 3.10 o superior.
- PyNaCl 1.5.0 o superior.
- libsodium, proporcionado mediante PyNaCl.

### Herramientas de benchmarking

Las demostraciones de medición de memoria requieren:

- psutil 5.9.0 o superior.

Puedes instalar esta dependencia opcional mediante:

```bash
pip install "fscryptography[benchmark]"
```

## Desarrollo y pruebas

Para instalar las dependencias de desarrollo:

```bash
pip install -e ".[benchmark]"
```
Para ejecutar las pruebas automatizadas:

```bash
pytest -v
```

## Compatibilidad de plataformas

La biblioteca está desarrollada en Python y utiliza PyNaCl como interfaz para libsodium.

### Estado de validación

| Plataforma | Estado |
|---|---|
| GNU/Linux | Validada |
| Windows | Pendiente de validación |
| macOS | Pendiente de validación |
| Termux | Pendiente de validación |
| Android (APK) | Desarrollo pendiente |

La compatibilidad definitiva se establecerá mediante pruebas en cada plataforma y entorno.

La aplicación APK para Android se desarrollará como un proyecto independiente que utilizará las capacidades criptográficas de la biblioteca.

## Seguridad y limitaciones

### Protección de los archivos

- El contenido de los archivos se cifra mediante XChaCha20-Poly1305 SecretStream.
- Los segmentos cifrados se autentican durante el descifrado.
- Las claves se generan mediante un generador criptográficamente seguro.
- Los nombres de archivo y la estructura de directorios no se cifran.
- La biblioteca no administra ni recupera claves perdidas.

### Responsabilidad sobre las claves

El usuario es responsable de almacenar y proteger sus claves.

Base64 no proporciona protección criptográfica. Es únicamente una codificación para representar datos binarios como texto.

### Alcance de seguridad

La biblioteca proporciona cifrado e integridad para archivos, pero no sustituye un sistema completo de gestión de secretos, copias de seguridad o control de acceso.

Antes de utilizarla con información importante, se recomienda validar su funcionamiento en el entorno de destino y mantener copias de seguridad independientes.

## Licencia

Consultar el archivo de licencia del proyecto.

## Documentación

La documentación técnica del proyecto está disponible en `docs/`:

- [API pública](docs/api.md): clases, funciones, parámetros y ejemplos de uso.
- [Arquitectura](docs/architecture.md): estructura interna y flujo de operaciones.
- [Formato de archivo](docs/format.md): estructura y organización de los archivos cifrados.
- [Seguridad](docs/security.md): algoritmos, gestión de claves, integridad y limitaciones.