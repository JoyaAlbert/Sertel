# Práctica 5 — Aplicación web en el lado servidor con Flask

- **Asignatura:** Servicios Telemáticos.
- **Titulación:** Grado GITT.
- **Integrante:** Alberto Joya Pinçu.
- **Horario de laboratorio:** viernes a las 17:00.
- **Repositorio:** https://github.com/JoyaAlbert/Sertel

## Material de partida

- `S12GP_Server_p5.pdf`: enunciado de la práctica.
- `SerTel26-27-P5.zip`: archivo original con el esqueleto proporcionado.
- `SerTel26-27-P5/`: contenido descomprimido del esqueleto.

## Estructura del proyecto

- `SerTel26-27-P5/emulador/`: emulador del dispositivo IROOM.
- `SerTel26-27-P5/iroom/`: aplicación Flask, configuración, plantillas y recursos estáticos.
- `SerTel26-27-P5/iroom/sensor2dbs.py`: puente entre los sensores, la base de datos y los actuadores.
- `SerTel26-27-P5/test/`: utilidad para insertar valores de prueba en MySQL.

El código proporcionado es un esqueleto pendiente de completar según el enunciado.

## Preparación en la máquina virtual (puntos 3 a 5)

- Entorno Python: `/home/alberto/p5/.venv`.
- Proyecto: `/home/alberto/p5/SerTel26-27-P5/`.
- Base de datos reutilizada de la P4: `iroom`; tabla añadida para la P5: `sensors`.
- Usuario de la P5: `adroom@localhost`, con permisos de lectura y modificación de registros de `sensors`.
- SQL de preparación: `SerTel26-27-P5/iroom/config/setup_p5.sql`.
- Variable `IROOM_SETTINGS` añadida a `~/.bashrc` en la máquina virtual y apuntando a `/home/alberto/p5/SerTel26-27-P5/iroom/config/iroom.cfg`.
- La copia de configuración de la máquina virtual tiene una clave de sesión aleatoria y permisos `600`.

Al entrar por SSH, activar el entorno con:

```bash
source ~/p5/.venv/bin/activate
```

Se han comprobado las dependencias, la carga de configuración y las conexiones con `mysql.connector` y Flask-MySQL. Los registros de las tablas de la P4 se conservan. La aplicación completa sigue pendiente de implementar.

## Memoria

`Memoria_P5.docx` recoge en primera persona los pasos realizados desde el punto 3. Se irá ampliando con los siguientes apartados conforme se realicen.

## Emulador (punto 6)

El emulador se ha iniciado en segundo plano en la máquina virtual, en `127.0.0.1:8000`, con el entorno Python de la P5. El registro está en `~/p5/emulador.log` y su PID en `~/p5/emulador.pid`. Es necesario volver a iniciarlo después de reiniciar la máquina virtual.

Para iniciarlo manualmente en la máquina virtual:

```bash
cd ~/p5/SerTel26-27-P5/emulador
~/p5/.venv/bin/python -u -m flask --app emuiroom run --host 127.0.0.1 --port 8000 --no-reload --no-debugger
```

Se ha abierto un túnel SSH desde el ordenador para probarlo en el navegador. Si se cierra, se puede abrir de nuevo desde el ordenador manteniendo esta terminal abierta:

```bash
ssh -N -L 127.0.0.1:8000:127.0.0.1:8000 -p 2222 alberto@127.0.0.1
```

Rutas de prueba: `http://localhost:8000/temperature`, `/humidity`, `/light`, `/sound` y `/motion`. Devuelven JSON con valores aleatorios. Se han verificado las cinco rutas y los tres actuadores RGB (`PUT /red/74`, `PUT /green/69`, `PUT /blue/63`), todos con HTTP 200.

## Puente entre sensores y MySQL (punto 7)

Se ha completado `SerTel26-27-P5/iroom/sensor2dbs.py` en local y se ha copiado a la máquina virtual. Consulta los cinco sensores una vez por ciclo y guarda solo las lecturas que cambien. Una primera lectura igual a cero también se guarda. Consulta los colores RGB en MySQL y envía los cambios mediante PUT al emulador.

El programa utiliza `iroom.cfg`, indicado por `IROOM_SETTINGS`, o el archivo `config/iroom.cfg` situado junto al script. La API se configura con `IROOM_SERVER` y, por defecto, es `http://127.0.0.1:8000`. La conexión MySQL usa autocommit para confirmar cada inserción y detectar los cambios realizados desde otras conexiones.

Se ha eliminado el borrado y la recreación de la tabla al arrancar. Se recuperan las últimas lecturas y solo se inicializan en `20` los componentes RGB que no existan. Al reiniciar se sincronizan los colores guardados con el emulador. Los errores HTTP o de escritura no se guardan como lecturas; los colores fallidos se vuelven a intentar en el siguiente ciclo.

El puente se ha dejado activo en segundo plano en la máquina virtual. Registro: `~/p5/sensor2dbs.log`; PID: `~/p5/sensor2dbs.pid`. Después de reiniciar la máquina virtual hay que arrancar el emulador y el puente de nuevo. Para ejecutar el puente manualmente, si no está ya activo:

```bash
cd ~/p5/SerTel26-27-P5/iroom
~/p5/.venv/bin/python -u sensor2dbs.py
```

Para ver su actividad:

```bash
tail -f ~/p5/sensor2dbs.log
```

Para consultar las lecturas desde phpMyAdmin, con el usuario de la P4, seleccionar `iroom` y ejecutar:

```sql
SELECT * FROM sensors ORDER BY time DESC LIMIT 20;
```

Pruebas del puente, desde la raíz del proyecto en la máquina virtual:

```bash
cd ~/p5/SerTel26-27-P5
~/p5/.venv/bin/python -m unittest discover -s test -p 'test_*.py' -v
```

Han pasado nueve pruebas automáticas. También se ha comprobado el funcionamiento con el emulador y MySQL reales, la detección de cambios RGB desde otra conexión y la conservación del historial al reiniciar.

## Validación del puente (punto 8)

Comprobado el 14 de diciembre de 2026. Se han vuelto a iniciar el emulador y el puente, que estaban detenidos.

- Sensores → MySQL: de 1.575 a 1.588 registros durante la comprobación, con los cinco sensores representados y sin perder ninguna fila anterior.
- MySQL → emulador: insertados desde otra conexión los colores `red=16`, `green=17` y `blue=17`; confirmados los tres envíos y las tres respuestas HTTP 200 en los registros de los procesos.
- Restaurados los colores anteriores (`red=255`, `green=0`, `blue=0`) y confirmada su sincronización con el emulador.

Resultado: punto 8 superado. Evidencia: `Verificacion_P8.txt`. La memoria Word se ha ampliado con esta comprobación. Ambos procesos se han dejado activos en la máquina virtual.

## Web de sensores (punto 9)

Se han completado `iroom/iroom.py` y `iroom/templates/sensors.html`, conservando el diseño del esqueleto. Un bucle consulta los cinco sensores en MySQL y envía los cambios mediante SSE. `EventSource` recibe los datos y una sola función de JavaScript actualiza el número y la barra correspondientes.

La aplicación se ha dejado activa en la máquina virtual, en `127.0.0.1:5000`, con un túnel SSH desde el ordenador. Entrar en `http://localhost:5000/login`, con usuario `administrador` y contraseña `admin`. La ruta de sensores y la conexión SSE comprueban que se haya iniciado sesión; la revisión completa de autenticación corresponde al punto 10. Iluminación sigue pendiente del punto 11.

Comprobado en el navegador: los cinco indicadores reciben datos y cambian sin recargar. También se han comprobado dos conexiones SSE independientes, incluyendo una primera lectura de movimiento igual a cero. Evidencia: `Verificacion_P9.txt`.

Registro de Flask: `~/p5/iroom.log`; PID: `~/p5/iroom.pid`. Si la aplicación está detenida, se puede arrancar en la máquina virtual con:

```bash
cd ~/p5/SerTel26-27-P5/iroom
source ~/p5/.venv/bin/activate
python -u iroom.py
```

Para abrir el túnel del puerto 5000 desde el ordenador, si no está ya abierto:

```bash
ssh -N -L 127.0.0.1:5000:127.0.0.1:5000 -p 2222 alberto@127.0.0.1
```

## Login y rutas protegidas (punto 10)

Se ha añadido la misma comprobación sencilla de sesión a `/iluminacion` y `/setcolor` que ya tenían `/sensors` y `/update_sensor`:

```python
if not session.get('logged_in'):
    return redirect(url_for('login'))
```

El login usa `request.form.get(...)` para rechazar también los formularios incompletos sin provocar errores, con el mensaje `Usuario o contraseña incorrectos`. Las credenciales siguen siendo `administrador` / `admin`, definidas en la configuración de laboratorio. `/logout` elimina la marca de sesión y vuelve al inicio.

Se han comprobado las cuatro rutas sin sesión, con sesión y después de salir, además de credenciales incorrectas y una cookie inválida. El inicio, el login y los recursos estáticos siguen siendo públicos. Evidencia: `Verificacion_P10.txt`. La ruta `/setcolor` ya está protegida, pero su funcionalidad sigue pendiente del punto 11 (respuesta 501 tras iniciar sesión).

## Control del color (punto 11)

Se ha completado `/setcolor` conservando el GET y el AJAX del esqueleto. Recibe `color`, comprueba el formato `#RRGGBB`, convierte cada par hexadecimal con `int(..., 16)` e inserta `red`, `green` y `blue` en `sensors`. Confirma las tres inserciones y devuelve el color en JSON. En `iluminacion.html` solo se ha activado la línea del resultado: `Color guardado: ...`. El diseño y el selector son los originales.

Para probarlo: entrar con `administrador` / `admin` en `http://localhost:5000/login`, pulsar **Iluminación**, elegir un color y pulsar **Envía color**. El puente envía los componentes RGB al emulador. Para ver su recepción en la máquina virtual:

```bash
grep -aE 'Color |PUT /(red|green|blue)/' ~/p5/emulador.log | tail -n 15
```

En las pruebas se detectó que dos colores guardados en el mismo segundo podían empatar en `time`. Se ha ejecutado `iroom/config/setup_color.sql` para dar precisión de microsegundos al mismo campo (`TIMESTAMP(6)`). Se comprobaron los 8.005 registros previos y todos se conservaron. Se mantiene la misma estructura de tres columnas.

## Acortador de URLs (punto 12)

Se ha añadido la ruta `/URL/<codigo>`, protegida por login. Consulta la tabla `urls` y redirige a la URL guardada. Si el código no existe, vuelve al inicio. No se han añadido formularios ni cambiado el menú del esqueleto: las direcciones se introducen por SQL.

La tabla y los ejemplos se preparan con `iroom/config/setup_urls.sql`, ejecutado como administrador de MariaDB. El usuario `adroom` solo necesita SELECT sobre esta tabla; `codigo` es la clave primaria y `url` contiene el destino. Ejemplos ya creados:

- `http://localhost:5000/URL/Python` → `https://www.python.org/`
- `http://localhost:5000/URL/Flask` → `https://flask.palletsprojects.com/`
- `http://localhost:5000/URL/NoExiste` → página de inicio.

Para añadir un enlace desde phpMyAdmin con el usuario de administración de la P4:

```sql
INSERT INTO urls(codigo, url)
VALUES ('MiEnlace', 'https://www.python.org/');
```

Después se abre `http://localhost:5000/URL/MiEnlace` estando autenticado. Cada código debe ser único.

Se han probado colores válidos e incorrectos, cambios rápidos, el envío completo al emulador, códigos existentes e inexistentes y el acceso antes y después de cerrar sesión. Evidencia: `Verificacion_P11_P12.txt`. Código actualizado en local y en la máquina virtual; Flask sigue activo en el puerto 5000. Word y guía de Obsidian ampliados hasta el punto 12.

## Revisión final y GitHub (punto 13)

Revisión realizada el 14 de diciembre de 2026:

- Código, plantillas, recursos, SQL y pruebas de local y de la máquina virtual comparados mediante SHA-256: coinciden. El archivo de configuración privado de la máquina virtual conserva su propia clave de sesión.
- Todos los archivos Python compilan y las nueve pruebas del puente pasan.
- Los cinco sensores del emulador responden correctamente y el puente sigue añadiendo lecturas a MySQL.
- Login, páginas, recursos estáticos y recepción de los cinco sensores por SSE comprobados.
- Color enviado desde la web, guardado en MySQL y aceptado por los tres componentes del emulador. Se restauró el color que había antes de la prueba.
- Acortador comprobado con los dos ejemplos y con un código inexistente.
- Las cinco rutas privadas exigen login antes de entrar y después de salir.

Evidencia funcional: `Verificacion_P13.txt`. La carpeta `p5` se guarda en un commit propio en la rama `main` del repositorio [JoyaAlbert/Sertel](https://github.com/JoyaAlbert/Sertel/tree/main/p5). La memoria y la guía de presentación de Obsidian incluyen los pasos de la revisión.

Los puntos 1 a 13 de la lista de trabajo están completos. Las dos mejoras adicionales realizadas se describen a continuación. Queda confirmar en el aula virtual la fecha y el formato de entrega.

## Dos mejoras adicionales (punto 14)

Se han añadido **URLs** e **Histórico** al menú, conservando el estilo del esqueleto. Ambas páginas exigen login (`administrador` / `admin`). No se han añadido alertas ni librerías nuevas.

### Añadir URLs desde la web

Entrar en `http://localhost:5000/urls`, escribir un código de 1 a 30 letras o números y una dirección completa que empiece por `http://` o `https://`, y pulsar **Guardar enlace**. La página muestra el listado y un enlace corto para abrir cada destino.

La misma ruta `/urls` muestra el formulario con GET y guarda con POST. Los campos incorrectos muestran un mensaje y no se insertan. Si el código ya existe, se conserva su destino y se pide elegir otro código. Los campos se mantienen para poder corregirlos.

Para que Flask pueda guardar los enlaces se ha ampliado el permiso de `adroom` sobre `urls` a SELECT e INSERT en `config/setup_urls.sql`, ya ejecutado en la máquina virtual.

### Histórico de temperatura

Entrar en `http://localhost:5000/historico`. Se muestran las últimas 20 temperaturas, de la más reciente a la más antigua, con fecha, valor y una barra HTML `meter`. **Actualizar** vuelve a consultar los datos. No hay JavaScript nuevo ni un sistema de gráficos adicional.

Se utiliza la tabla `sensors` existente con `WHERE nombre='temperature' ORDER BY time DESC LIMIT 20`. Si aún no hay datos, se muestra un mensaje en vez de una tabla vacía sin explicación.

Se han probado el alta, el listado y la redirección de enlaces, los duplicados, los campos incorrectos, las veinte lecturas, la actualización en el navegador, los estados vacíos mediante una conexión simulada y el acceso antes y después de cerrar sesión. Evidencia: `Verificacion_Extras.txt`. Word y guía de Obsidian ampliados con estas mejoras.
