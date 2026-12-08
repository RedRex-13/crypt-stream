# Seguridad de crypt-stream

## 1. Objetivo y alcance

`crypt-stream` es una biblioteca de Python diseñada para cifrar y descifrar archivos mediante procesamiento por bloques (*streaming*).

La implementación utiliza el mecanismo **XChaCha20-Poly1305 SecretStream** de libsodium, proporcionado a través de PyNaCl.

Su objetivo principal es proteger:

- La confidencialidad del contenido de los archivos.
- La integridad de los datos cifrados.
- La autenticidad de los segmentos procesados.
- La detección de modificaciones y flujos incompletos.

El procesamiento por bloques permite trabajar con archivos sin necesidad de cargar todo su contenido en memoria.

Sin embargo, `crypt-stream` no sustituye un sistema completo de gestión de secretos, el cifrado del almacenamiento ni otras medidas de seguridad del sistema operativo.

Las garantías de seguridad dependen de la implementación, de las bibliotecas criptográficas utilizadas y del entorno en el que se ejecuta la aplicación.

## 2. Construcción criptográfica

`crypt-stream` utiliza **XChaCha20-Poly1305 SecretStream**, una construcción criptográfica autenticada proporcionada por libsodium.

A través de PyNaCl, la biblioteca utiliza las operaciones de cifrado y descifrado de flujos autenticados.

Esta construcción proporciona:

- **Confidencialidad:** impide que una persona sin la clave pueda recuperar el contenido original.
- **Autenticidad:** permite verificar que los segmentos recibidos corresponden a datos autenticados.
- **Integridad:** permite detectar modificaciones en los datos cifrados.
- **Detección de truncamiento:** permite detectar flujos que no han terminado correctamente.
- **Verificación de finalización:** permite comprobar que el flujo contiene su marcador de finalización autenticado.

La protección criptográfica se aplica al contenido procesado por el flujo. No debe interpretarse como una protección automática de los nombres de archivo, las rutas o los metadatos externos.

La seguridad del sistema también depende de la generación, conservación y utilización correcta de las claves.

## 3. Generación de claves

Las claves se generan mediante un generador criptográficamente seguro.

La longitud de clave utilizada es de **32 bytes**.

La forma recomendada de generar una clave es utilizar la API proporcionada por la propia biblioteca:

```python
import crypt_stream

secret_key = crypt_stream.key.generate()
```

No se recomienda generar claves utilizando funciones aleatorias convencionales que no estén diseñadas para fines criptográficos.

Tampoco deben utilizarse contraseñas directamente como claves.

Una contraseña suele tener menos entropía que una clave criptográfica generada aleatoriamente. Si se desea derivar una clave a partir de una contraseña, debe utilizarse una función de derivación de claves adecuada, con parámetros y almacenamiento de sal correctamente definidos.

La derivación de claves mediante contraseñas no debe considerarse una funcionalidad disponible en la API salvo que se implemente y documente expresamente.

## 4. Almacenamiento y codificación de claves

La clave es necesaria para recuperar el contenido original de los archivos cifrados.

Por tanto, debe almacenarse de forma segura e independiente de los archivos cifrados.

Se recomienda evitar las siguientes prácticas:

- Guardar claves junto a los archivos cifrados.
- Incluir claves directamente en el código fuente.
- Subir claves a repositorios públicos o privados sin protección adecuada.
- Compartir claves mediante canales de comunicación inseguros.
- Imprimir claves en registros, terminales o mensajes de error.
- Almacenar claves en ubicaciones accesibles para usuarios no autorizados.

### Codificación Base64

La biblioteca permite codificar y decodificar claves mediante Base64.

Por ejemplo:

```python
encoded_key = crypt_stream.key.encode(secret_key)
```

Base64 es un mecanismo de representación de datos, no un mecanismo de cifrado.

Una clave codificada puede recuperarse mediante la operación inversa:

```python
decoded_key = crypt_stream.key.decode(encoded_key)
```

Por tanto, cualquier persona que obtenga una representación Base64 de la clave puede recuperar la clave original.

La codificación Base64 no debe utilizarse como medida de protección ni como sustituto de un sistema de almacenamiento seguro.

## 5. Autenticación e integridad de los datos

Durante el descifrado, la biblioteca verifica la autenticidad de los segmentos del flujo.

Si los datos han sido modificados, la clave es incorrecta o el flujo está incompleto, la operación debe fallar.

La verificación criptográfica permite detectar, entre otros casos:

- Modificaciones en los datos cifrados.
- Segmentos dañados.
- Segmentos incompletos.
- Flujos truncados.
- Claves incorrectas.
- Ausencia de una finalización válida.

El marcador de finalización autenticado es necesario para considerar que el flujo se ha procesado completamente.

La biblioteca no debe presentar un archivo parcialmente descifrado como si fuera un resultado válido.

La integridad criptográfica tampoco garantiza que el archivo original estuviera libre de modificaciones o malware antes de cifrarse.

## 6. Operaciones sobre archivos y sustitución atómica

Las operaciones públicas de cifrado y descifrado se realizan mediante:

```python
manager.file.encrypt(path)
manager.file.decrypt(path)
```

Ambas operaciones trabajan sobre el archivo indicado y sustituyen su contenido por el resultado correspondiente.

Para evitar reemplazar el archivo original con un resultado parcial, la implementación utiliza un archivo temporal durante el procesamiento.

De forma general, el procedimiento consiste en:

1. Validar el archivo de entrada.
2. Preparar un destino temporal.
3. Procesar el contenido por bloques.
4. Completar las comprobaciones correspondientes.
5. Sustituir el archivo original por el resultado mediante `os.replace()`.

La sustitución se realiza después de completar correctamente el procesamiento y las comprobaciones correspondientes.

Si el procesamiento o las comprobaciones fallan antes de la sustitución, la biblioteca no reemplaza el archivo original con el resultado incompleto.

### Datos presentes durante la operación

Durante el cifrado, el archivo original permanece en claro hasta que se completa la sustitución.

Durante el descifrado, el archivo temporal puede contener el contenido original en claro antes de que se realice la sustitución.

Por este motivo, el directorio temporal y el sistema de archivos que lo contiene deben disponer de permisos y controles de acceso adecuados.

El usuario debe tener en cuenta que los datos temporales también pueden estar sujetos a las políticas de copias de seguridad, snapshots, journaling y otros mecanismos del sistema de almacenamiento.

### Alcance de la sustitución

`os.replace()` permite sustituir una ruta por otra de forma atómica en las condiciones admitidas por el sistema de archivos.

Esto ayuda a evitar que otros procesos observen un archivo parcialmente escrito durante la sustitución.

Sin embargo, la atomicidad de la sustitución no equivale a una garantía de durabilidad frente a cualquier fallo de alimentación, fallo del sistema o problema del dispositivo de almacenamiento.

## 7. Límites del borrado de datos

La sustitución de un archivo mediante `os.replace()` no garantiza que los datos anteriores hayan sido eliminados físicamente de forma irrecuperable.

Aunque la ruta original pase a contener el nuevo contenido, pueden permanecer bloques anteriores en el dispositivo de almacenamiento.

Esto puede ocurrir especialmente en:

- Unidades SSD.
- Sistemas de archivos con copy-on-write.
- Sistemas de archivos con journaling.
- Snapshots.
- Copias de seguridad.
- Cachés del sistema.
- Sistemas de sincronización.
- Dispositivos que reasignan bloques internamente.

También pueden existir copias del contenido en ubicaciones ajenas al control de la biblioteca.

Por tanto, el cifrado in-place no debe describirse como un mecanismo de borrado seguro.

Si el objetivo es proteger datos frente a su recuperación después de una sustitución, deben utilizarse medidas adicionales apropiadas para el dispositivo y el sistema de almacenamiento.

## 8. Bloqueos y modificaciones concurrentes

La biblioteca utiliza mecanismos de bloqueo para coordinar operaciones cooperantes sobre un mismo archivo.

También realiza comprobaciones de determinados atributos del archivo antes de sustituirlo.

Estas medidas ayudan a detectar modificaciones concurrentes y a reducir el riesgo de que una operación sustituya un archivo que haya cambiado durante el procesamiento.

Sin embargo, los bloqueos son mecanismos cooperativos.

Esto significa que:

- Solo coordinan correctamente los procesos que respetan el mismo mecanismo de bloqueo.
- Otros programas pueden modificar el archivo sin respetarlo.
- No impiden todas las modificaciones externas.
- No eliminan todas las posibles condiciones de carrera.
- No constituyen una protección absoluta frente a procesos maliciosos.

Las comprobaciones de atributos tampoco garantizan por sí solas que no exista ninguna modificación concurrente.

El usuario debe evitar realizar operaciones simultáneas sobre los mismos archivos desde aplicaciones que no respeten el mecanismo de coordinación utilizado por la biblioteca.

## 9. Validación de rutas y enlaces simbólicos

Antes de realizar una operación, la implementación valida la ruta del archivo.

La biblioteca está diseñada para trabajar con archivos regulares.

Los enlaces simbólicos no se aceptan como archivos de entrada válidos.

Estas comprobaciones ayudan a evitar operaciones accidentales sobre destinos distintos de los esperados.

No obstante, la validación de una ruta no constituye una protección absoluta frente a todas las condiciones de carrera relacionadas con el sistema de archivos.

Por ejemplo, otro proceso con permisos suficientes podría modificar una ruta o sus directorios durante una operación.

Se recomienda:

- Trabajar con rutas de confianza.
- Evitar directorios controlados por terceros.
- No operar sobre archivos que puedan ser sustituidos maliciosamente.
- Restringir los permisos de los directorios utilizados.
- Evitar que usuarios no autorizados puedan modificar las ubicaciones de trabajo.

## 10. Gestión de claves en memoria

El gestor conserva una copia mutable de la clave para realizar las operaciones criptográficas.

Al cerrar el gestor, esa copia concreta se sobrescribe con ceros.

El uso recomendado es mediante un administrador de contexto:

```python
with crypt_stream.Manager(key=secret_key) as manager:
    manager.file.encrypt("documento.pdf")
```

El uso de `with` permite ejecutar el procedimiento de cierre al finalizar el bloque, incluso cuando se produce una excepción.

La sobrescritura de la copia interna de la clave reduce el tiempo durante el cual esa copia permanece disponible.

Sin embargo, esta medida no garantiza que todas las copias de la clave hayan desaparecido de la memoria.

Python, PyNaCl, libsodium y el propio entorno de ejecución pueden mantener otras copias temporales o internas.

También pueden existir copias en memoria relacionadas con:

- Variables del programa.
- Objetos inmutables.
- Argumentos de funciones.
- Operaciones de codificación y decodificación.
- Bibliotecas externas.
- Mecanismos de intercambio de memoria (*swap*).
- Volcados de memoria (*core dumps*).

Por tanto, la sobrescritura de la copia interna no debe interpretarse como una garantía de eliminación completa de secretos de la memoria del proceso.

## 11. Metadatos no protegidos

`crypt-stream` cifra el contenido de los archivos, pero no cifra automáticamente todos los elementos asociados al sistema de archivos.

Entre los datos que pueden permanecer visibles se encuentran:

- Nombres de archivo.
- Rutas.
- Nombres de directorios.
- Estructura de directorios.
- Permisos del sistema de archivos.
- Fechas de creación, modificación o acceso, según el sistema.
- Tamaño aproximado del archivo.
- Información externa asociada al archivo.

Estos metadatos pueden revelar información sobre los datos protegidos, incluso cuando su contenido está cifrado.

Por ejemplo, un nombre de archivo puede revelar el tipo de documento o la identidad de su propietario.

Si también es necesario proteger los nombres, las rutas o la estructura de directorios, debe utilizarse una solución adicional que contemple expresamente esa necesidad.

## 12. Gestión de errores y archivos incompletos

Las operaciones pueden fallar por diferentes motivos, entre ellos:

- Claves incorrectas.
- Errores de autenticación.
- Datos cifrados modificados.
- Flujos truncados o incompletos.
- Formatos incompatibles.
- Permisos insuficientes.
- Problemas de acceso al sistema de archivos.
- Errores de lectura o escritura.
- Interrupciones durante el procesamiento.

Ante estos errores, la biblioteca debe evitar sustituir el archivo original por un resultado incompleto.

Los archivos temporales utilizados durante una operación deben gestionarse de forma que los resultados parciales no se confundan con archivos válidos.

Los errores tampoco deben incluir claves, contenido sensible ni información secreta del archivo procesado.

El usuario debe tratar cualquier operación fallida como una operación no completada y no asumir que el archivo resultante es válido.

## 13. Modelo de amenazas

`crypt-stream` está orientada a proteger la confidencialidad e integridad del contenido de los archivos frente a personas que no disponen de la clave correcta.

Su modelo de seguridad presupone que la clave permanece protegida y que el entorno de ejecución no está comprometido.

La biblioteca no pretende proteger frente a:

- Malware ejecutado con permisos suficientes.
- Un sistema operativo comprometido.
- Acceso no autorizado a la clave.
- Captura de la clave mientras se utiliza.
- Modificaciones maliciosas de la implementación.
- Procesos externos con permisos suficientes para manipular los archivos.
- Acceso físico al dispositivo sin medidas de protección adicionales.
- Recuperación de bloques antiguos del almacenamiento.
- Exposición de nombres, rutas y otros metadatos.
- Copias del contenido conservadas por aplicaciones externas.
- Compromiso de las dependencias o del entorno de ejecución.

El cifrado de un archivo no protege automáticamente el contenido cuando este vuelve a estar disponible en claro durante una operación de descifrado.

## 14. Buenas prácticas de seguridad

Para utilizar la biblioteca de forma responsable, se recomienda:

1. Generar claves mediante `crypt_stream.key.generate()`.
2. Utilizar claves criptográficamente aleatorias de la longitud requerida.
3. Almacenar las claves de forma segura e independiente de los archivos cifrados.
4. No incluir claves en el código fuente ni en repositorios.
5. No compartir claves junto con los archivos cifrados.
6. No confundir la codificación Base64 con el cifrado.
7. Utilizar sistemas de archivos con permisos adecuados.
8. Evitar trabajar en directorios controlados por usuarios no autorizados.
9. Mantener Python, PyNaCl y libsodium actualizados.
10. Cerrar correctamente los gestores de operaciones.
11. Evitar modificaciones concurrentes sobre los mismos archivos.
12. No interrumpir deliberadamente las operaciones.
13. Comprobar la recuperación de archivos antes de utilizar la biblioteca con datos importantes.
14. Mantener copias de seguridad independientes y protegidas.
15. No asumir que la sustitución in-place equivale a un borrado físico seguro.
16. Proteger los archivos temporales y las ubicaciones de trabajo.
17. No almacenar claves ni contenido sensible en registros o mensajes de error.

Antes de utilizar la biblioteca con información importante, es recomendable probar tanto el cifrado como el descifrado y comprobar que los archivos recuperados coinciden con los originales.

## 15. Alcance de las garantías y auditoría

Las garantías descritas en este documento dependen de varios factores:

- La implementación de `crypt-stream`.
- La corrección de PyNaCl y libsodium.
- La seguridad de la clave utilizada.
- La integridad del entorno de ejecución.
- El comportamiento del sistema operativo.
- Las características del sistema de archivos.
- La configuración y los permisos del almacenamiento.

El uso de una biblioteca criptográfica reconocida no implica que la aplicación que la utiliza esté libre de vulnerabilidades.

En particular, el uso de libsodium no significa que `crypt-stream` haya sido sometida a una auditoría criptográfica independiente.

Antes de utilizar la biblioteca para proteger información crítica, se recomienda realizar:

- Una revisión independiente de seguridad.
- Pruebas de integridad y autenticación.
- Pruebas de truncamiento y modificación de datos.
- Pruebas de recuperación ante errores.
- Pruebas de concurrencia.
- Pruebas en las plataformas y sistemas de archivos objetivo.

Este documento describe el diseño de seguridad y sus limitaciones, pero no constituye una certificación ni una garantía absoluta de seguridad.

---

**Nota:** La seguridad de los archivos cifrados depende especialmente de la protección de la clave. Si la clave se pierde, puede resultar imposible recuperar los datos. Si la clave queda expuesta, una persona que la obtenga podrá intentar descifrar los archivos correspondientes.
