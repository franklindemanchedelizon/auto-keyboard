# Auto Keyboard

Utilidad de escritorio para Windows que envía pulsaciones de teclado de forma
automática **a una hora exacta** o tras una **cuenta regresiva**. Pensada para
tareas repetitivas: confirmar un diálogo, refrescar una pantalla, disparar una
secuencia de teclas sin estar presente.

Construida en Python con una interfaz gráfica simple (Tkinter).

## Características

- Dispara a una **hora exacta del sistema** (HH:MM:SS) o por **cuenta regresiva**.
- Envía una **tecla** o una **secuencia** (ej. `1 2 3 enter`).
- **Captura de teclas**: presiona la tecla y la app la reconoce sola — no hay
  que escribir el nombre a mano.
- Acción configurable: **una sola pulsación** o **repetir cada N segundos**.
- **Atajo global F6** para iniciar/detener sin volver a la ventana.

## Requisitos

- Windows
- Python 3.8 o superior
- Librería `keyboard`

## Instalación (desde el código)

```bash
pip install -r requirements.txt
python auto_keyboard.py
```

> En Windows conviene ejecutarlo **como Administrador** para que el atajo global
> F6 y el envío de teclas funcionen sin restricciones.

## Uso

1. Escribe o **captura** la tecla/secuencia a enviar.
2. Elige cuándo dispara: hora exacta o cuenta regresiva.
3. Elige la acción: una vez, o repetir cada N segundos.
4. Deja abierta y con el foco la ventana donde quieres que caigan las teclas.
5. Presiona **Iniciar** (o **F6**).

## Formato de la secuencia de teclas

Separa cada tecla con un espacio:

| Ejemplo         | Qué hace                          |
|-----------------|-----------------------------------|
| `enter`         | Un Enter                          |
| `1 2 3 enter`   | Teclea 1, 2, 3 y luego Enter      |
| `f5`            | F5                                |
| `windows`       | Tecla de Windows                  |
| `delete`        | Supr / Delete                     |
| `ctrl+c`        | Combo Ctrl + C                    |

## Compilar a .exe (opcional)

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "AutoKeyboard" auto_keyboard.py
```

El ejecutable queda en la carpeta `dist/`.

## Limitaciones conocidas

- **No puede simular `Ctrl+Alt+Delete`**: Windows lo bloquea a nivel de sistema
  por seguridad. Ningún programa puede hacerlo.
- **Depende del foco**: las teclas caen en la ventana que tenga el foco al
  momento de disparar. Deja esa ventana activa y sin que otra cosa la interrumpa.
- El envío de teclas y el atajo global suelen requerir **permisos de
  administrador** en Windows.

## Licencia

MIT — ver [LICENSE](LICENSE).

## Autor

Franklin — [Frande Connection SRL](https://frandeconnection.com)
