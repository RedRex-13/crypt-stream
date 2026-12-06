# Seguridad de fscryptography

## 1. Objetivo de seguridad

fscryptography proporciona cifrado autenticado para el contenido de archivos.

Utiliza XChaCha20-Poly1305 SecretStream mediante PyNaCl y libsodium.

Sus objetivos principales son:

- Proteger la confidencialidad del contenido.
- Detectar modificaciones en los datos cifrados.
- Detectar archivos incompletos.
- Rechazar claves incorrectas.
- Evitar presentar resultados parciales como archivos completos.

## 2. Algoritmo criptográfico

La biblioteca utiliza XChaCha20-Poly1305 SecretStream.

Este mecanismo proporciona:

- Cifrado autenticado.
- Verificación de integridad.
- Procesamiento secuencial de segmentos.
- Identificación del segmento final.

## 3. Generación de claves

Las claves se generan mediante `secrets.token_bytes()`.

El tamaño requerido es de 32 bytes.

Cada clave debe tratarse como un secreto independiente.

La biblioteca no proporciona actualmente un mecanismo de recuperación de claves perdidas.

## 4. Codificación Base64

La biblioteca permite representar las claves mediante Base64.

Base64 no es cifrado ni proporciona confidencialidad.

Cualquier persona que obtenga una clave codificada puede recuperar su representación binaria.

Las claves deben almacenarse utilizando mecanismos de protección adecuados.

## 5. Gestión de claves en memoria

Manager conserva una copia mutable de la clave mediante `bytearray`.

Al ejecutar `manager.close()`, esa copia se sobrescribe con ceros.

Esta operación no garantiza la eliminación física de todas las copias existentes en memoria.

Python y las bibliotecas criptográficas nativas pueden mantener copias temporales que no están bajo el control directo de Manager.

## 6. Integridad de los archivos

Cada segmento se autentica durante el descifrado.

La biblioteca también comprueba:

- El identificador del formato.
- La versión.
- La cabecera criptográfica.
- La autenticidad de los segmentos.
- La presencia del marcador final.
- La ausencia de datos posteriores al marcador final.

Una operación fallida no debe producir un archivo de destino presentado como válido.

## 7. Protección de archivos originales

El cifrado y el descifrado utilizan archivos temporales.

El destino se sustituye mediante `os.replace()` cuando la operación termina correctamente.

El archivo de origen se conserva.

La atomicidad de la sustitución depende de las garantías del sistema de archivos.

## 8. Información que no se protege

La biblioteca cifra el contenido, pero no oculta:

- Nombres de archivos.
- Rutas.
- Estructura de directorios.
- Tamaño aproximado del contenido.
- Información estructural del formato.

## 9. Responsabilidades del usuario

El usuario debe:

- Proteger las claves.
- Mantener copias de seguridad.
- Evitar compartir claves junto con archivos cifrados.
- Comprobar la integridad de los archivos recuperados.
- Utilizar entornos de almacenamiento confiables.

## 10. Limitaciones

La biblioteca no sustituye:

- Un sistema de gestión de secretos.
- Un sistema de copias de seguridad.
- Un mecanismo de control de acceso.
- Una auditoría criptográfica independiente.

La compatibilidad y seguridad deben validarse en cada plataforma antes de utilizar la biblioteca con información importante.

