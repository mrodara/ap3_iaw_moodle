# Moodle local con Docker

Este proyecto permite poner en marcha una plataforma Moodle para practicar la administración de un aula virtual: crear cursos, gestionar usuarios, publicar contenidos y evaluar tareas. Utiliza Docker Compose y conserva los datos en volúmenes persistentes.

Está pensado para desarrollo y aprendizaje en el equipo local, **no para un despliegue en producción**.

## 1. Componentes del proyecto

| Componente                 | Función                                                                                                      |
| -------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `Dockerfile`             | Construye Moodle 4.5.17 sobre la imagen PHP 8.3/Apache de Moodle HQ y comprueba la integridad de la descarga. |
| `compose.yaml`           | Define los servicios `moodle`, `db` (PostgreSQL 16.13) y `cron`.                                        |
| `.env`                   | Configuración local de la contraseña de la base de datos y del puerto web; no se incluye en Git.            |
| `tests/check-config.sh`  | Comprueba la configuración de Compose sin instalar Moodle.                                                   |
| `tests/check-runtime.py` | Comprueba el instalador web, la conexión con PostgreSQL y los permisos de los directorios.                   |

El servicio `cron` ejecuta las tareas programadas de Moodle cada 60 segundos una vez que existe `config.php`, generado durante la instalación.

## 2. Requisitos previos

- Docker Engine con el complemento Docker Compose, o Docker Desktop, instalado y en ejecución.
- Conexión a Internet para descargar las imágenes y Moodle durante la primera construcción.
- Un navegador y el puerto local `8080` disponible, o un puerto alternativo.
- Para ejecutar las comprobaciones: una consola compatible con `sh` y Python 3. En Windows puedes utilizar WSL.

Comprueba que Docker está disponible:

```sh
docker --version
docker compose version
```

Abre una terminal en la carpeta del proyecto, donde se encuentra `compose.yaml`.

## 3. Configuración de la primera ejecución

### 3.1. Preparar el fichero `.env`

Si todavía no existe, crea un fichero llamado `.env` en la raíz del proyecto con este contenido, sustituyendo la contraseña de ejemplo por una propia:

```dotenv
DB_PASSWORD=sustituye_esto_por_una_clave_larga_y_unica
MOODLE_PORT=8080
```

Si el fichero ya existe, revisa su configuración sin sobrescribirlo. `DB_PASSWORD` es obligatorio; `MOODLE_PORT` es opcional y vale `8080` por defecto. Compose carga este fichero automáticamente.

No compartas ni subas `.env` al repositorio. La contraseña de PostgreSQL no es la contraseña de la cuenta administradora de Moodle.

> La contraseña de `.env` se aplica al inicializar la base de datos. Cambiarla después no modifica la contraseña de una base de datos ya creada y puede impedir la conexión.

### 3.2. Construir y arrancar los servicios

```sh
docker compose up -d --build
docker compose ps
```

La primera ejecución puede tardar varios minutos. El servicio web espera a que la base de datos esté preparada. Si necesitas revisar el arranque:

```sh
docker compose logs --tail=80 moodle db cron
```

### 3.3. Completar el instalador web

1. Abre [http://localhost:8080](http://localhost:8080), cambiando el puerto si has configurado otro.
2. Selecciona **Español - España (`es`)**, si está disponible. Si no aparece, completa la instalación en el idioma disponible y añade el paquete español posteriormente.
3. Comprueba las rutas y configura PostgreSQL con los siguientes valores:

| Campo                           | Valor                                                        |
| ------------------------------- | ------------------------------------------------------------ |
| Dirección web                  | `http://localhost:8080` o la URL con tu puerto configurado |
| Directorio de Moodle            | `/var/www/html`                                            |
| Directorio de datos             | `/var/moodledata`                                          |
| Tipo de base de datos           | PostgreSQL (`pgsql`)                                       |
| Servidor de base de datos       | `db` (no `localhost`)                                    |
| Nombre de la base de datos      | `moodle`                                                   |
| Usuario de la base de datos     | `moodle`                                                   |
| Contraseña de la base de datos | El valor de `DB_PASSWORD` de tu `.env`                   |
| Puerto de la base de datos      | `5432`                                                     |
| Prefijo de tablas               | `mdl_`                                                     |

4. Acepta las condiciones y revisa las comprobaciones del entorno. Resuelve los errores que impidan continuar antes de instalar.
5. Espera a que se creen las tablas y configura la cuenta administradora. Guarda sus credenciales en un lugar seguro: **no se crea automáticamente ningún administrador**.
6. Introduce el nombre completo y el nombre corto del sitio, y completa los datos solicitados.

Utiliza `localhost` de forma consistente: Moodle guarda la dirección del sitio durante la instalación. La aplicación solo se publica en la interfaz local del equipo y PostgreSQL no expone un puerto al exterior.

### 3.4. Ajustes iniciales recomendados

Entra con la cuenta administradora y revisa **Administración del sitio**:

- **Idioma → Paquetes de idioma**: instala Español - España si no lo hiciste durante la instalación. En **Ajustes de idioma**, selecciónalo como idioma predeterminado.
- **Ubicación → Ajustes de ubicación**: configura la zona horaria adecuada, por ejemplo `Europe/Madrid`.
- **Servidor → Tareas → Tareas programadas**: comprueba que las tareas se ejecutan. El servicio `cron` ya está incluido, no necesitas añadir otro cron en el equipo anfitrión.
- Si vas a enviar mensajes, configura un servidor SMTP en **Servidor → Correo electrónico → Configuración de correo saliente**. El proyecto no incluye un servidor de correo: no des por hecho que funcionarán las notificaciones o la recuperación de contraseñas.

Los nombres de algunas opciones pueden variar según el idioma, el tema y los permisos de la cuenta.

## 4. Uso habitual y comprobaciones

Accede a [http://localhost:8080](http://localhost:8080) e inicia sesión con la cuenta creada en el instalador. No hay cursos creados de antemano.

| Acción                                                 | Comando                                          |
| ------------------------------------------------------- | ------------------------------------------------ |
| Consultar el estado                                     | `docker compose ps`                            |
| Consultar los registros                                 | `docker compose logs --tail=80 moodle db cron` |
| Detener sin eliminar contenedores                       | `docker compose stop`                          |
| Arrancar contenedores detenidos                         | `docker compose start`                         |
| Crear o arrancar los servicios                          | `docker compose up -d`                         |
| Reiniciar el servicio web                               | `docker compose restart moodle`                |
| Eliminar contenedores y red, conservando los volúmenes | `docker compose down`                          |

Para validar la configuración:

```sh
sh tests/check-config.sh
```

Con los servicios arrancados y **antes de completar el instalador**, puedes comprobar el entorno:

```sh
python3 tests/check-runtime.py
```

La prueba de ejecución busca el formulario de instalación. Una vez instalado Moodle, deja de ser una comprobación general válida; revisa entonces el acceso al sitio, los registros y la ejecución de tareas desde la administración.

### Persistencia y precauciones

Los volúmenes `dbdata`, `moodlecode` y `moodledata` conservan, respectivamente, la base de datos, el código y la configuración, y los ficheros subidos.

- **No ejecutes `docker compose down -v` si quieres conservar la instalación**: elimina los volúmenes y sus datos.
- Detener los servicios no sustituye a realizar copias de seguridad. Antes de cambios importantes, respalda la base de datos, `moodledata` y la configuración de Moodle.
- Reconstruir la imagen no actualiza por sí solo el código de un volumen `moodlecode` existente. No utilices `--build` como procedimiento de actualización de Moodle.
- Para un despliegue remoto se necesita un plan específico de HTTPS, seguridad, correo y copias de seguridad; esta configuración no está preparada para ello.

## 5. Primeros pasos con Moodle

Para practicar, crea un curso de prueba, una cuenta de profesor y otra de alumno. Utiliza las cuentas de prueba para comprobar lo que ve cada rol, sin trabajar siempre como administrador.

### 5.1. Crear un curso

1. Como administrador, entra en **Administración del sitio → Cursos → Gestionar cursos y categorías** y selecciona **Crear un nuevo curso**. También puede aparecer el acceso **Añadir un nuevo curso**.
2. Indica el nombre completo, un nombre corto único y la categoría. Por ejemplo: «Introducción a Moodle» y `MOODLE01`.
3. Configura la visibilidad y las fechas de inicio y finalización.
4. Elige un formato, por ejemplo por temas o semanal, y guarda los cambios.
5. Abre el curso y activa el **Modo de edición** para organizar sus secciones.

Puedes mantener el curso oculto mientras lo preparas. Los alumnos no podrán acceder a él hasta que esté visible.

### 5.2. Crear usuarios y matricularlos

Crear una cuenta en el sitio y matricularla en un curso son operaciones distintas.

1. En **Administración del sitio → Usuarios → Cuentas → Añadir un nuevo usuario**, crea las cuentas de prueba con nombre de usuario, contraseña y los demás datos obligatorios.
2. Entra en el curso y abre **Participantes → Matricular usuarios**.
3. Busca la cuenta y asigna el rol adecuado: **Profesor** para gestionar contenidos o **Estudiante** para participar y entregar actividades.
4. Confirma la matriculación y comprueba la lista de participantes.

Si no aparece la opción, revisa que **Matriculación manual** esté habilitada en los métodos de matriculación del curso y que tu cuenta tenga permisos. Como alternativa, puedes habilitar **Auto-matriculación** y configurar una clave de acceso para que los usuarios con cuenta se matriculen por sí mismos. No confundas esa clave con la contraseña de su cuenta.

### 5.3. Subir contenidos y organizar el aula

Con el modo de edición activado, selecciona **Añadir una actividad o un recurso** en la sección correspondiente:

- **Archivo**: sube un PDF, una presentación u otro documento.
- **Carpeta**: agrupa varios ficheros para su descarga.
- **Página**: redacta contenido directamente en Moodle.
- **URL**: enlaza una web o un recurso externo.
- **Libro**: organiza materiales en capítulos.

También puedes arrastrar archivos a una sección del curso. Añade nombres claros, instrucciones y una estructura por temas. Guarda los cambios y comprueba el acceso con la cuenta de alumno.

PHP admite subidas de hasta `100M` y peticiones de hasta `100M` en esta imagen; el tamaño efectivo puede ser inferior por los límites del sitio, del curso o de la actividad. Una petición con varios ficheros comparte el límite total.

### 5.4. Crear una tarea y evaluar entregas

1. Añade una actividad de tipo **Tarea** en el curso.
2. Introduce el título, las instrucciones y, si procede, archivos de apoyo.
3. Configura las fechas: apertura de entregas, fecha de entrega y fecha límite. La fecha de entrega marca retrasos; la fecha límite impide nuevas entregas.
4. Selecciona el tipo de entrega: **Archivos enviados**, **Texto en línea** o ambos. Ajusta el número de archivos y su tamaño máximo.
5. Configura la calificación, por ejemplo sobre 10 puntos, y las opciones de retroalimentación. Guarda los cambios.
6. Accede con la cuenta de alumno, abre la tarea y realiza una entrega de prueba. Confirma el envío si la actividad lo requiere.
7. Con la cuenta de profesor, abre las entregas, asigna una nota y añade comentarios. Comprueba después que el alumno puede consultar la devolución.

### 5.5. Añadir otras actividades y revisar el curso

- **Foro**: crea un espacio de dudas o debate.
- **Cuestionario**: configura fechas, intentos y calificación; después añade preguntas al cuestionario. Crear la actividad no añade preguntas automáticamente.
- **Calificaciones**: revisa las notas y su organización desde el curso.
- **Finalización de actividad**: si habilitas el seguimiento, establece condiciones como visualizar un recurso o entregar una tarea.
- **Copia de seguridad del curso**: genera una copia desde el menú de administración del curso antes de reorganizarlo. No sustituye a la copia completa del sitio.

Antes de dar el curso por preparado, comprueba con el alumno de prueba que puede entrar, ver los materiales, entregar la tarea y consultar su nota.

## 6. Resolución de problemas frecuentes

| Problema                                 | Qué revisar                                                                                                                               |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| Compose indica que falta `DB_PASSWORD` | Comprueba que `.env` existe junto a `compose.yaml` y contiene una contraseña no vacía.                                               |
| No se abre la página                    | Revisa `docker compose ps`, los registros y el puerto de `.env`. Si otro programa ocupa `8080`, elige otro puerto antes de instalar. |
| El instalador no conecta con PostgreSQL  | Utiliza `db:5432`, base de datos y usuario `moodle`, y la contraseña de la inicialización de la base de datos.                       |
| No llegan correos                        | Configura SMTP y comprueba las tareas programadas; el proyecto no proporciona un servidor de correo.                                       |
| Un alumno no ve el curso o una actividad | Comprueba matriculación, rol, visibilidad, fechas y restricciones de acceso.                                                              |
| Un archivo no se puede subir             | Revisa el tamaño permitido en PHP, en el sitio, en el curso y en la actividad.                                                            |

## 7. Documentación de referencia

- [Documentación de Moodle en español](https://docs.moodle.org/es/)
- [Documentación de Docker Compose](https://docs.docker.com/compose/)
