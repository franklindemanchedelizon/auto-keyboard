"""
Auto Keyboard (v4)
------------------
  - Dispara a una hora exacta del sistema (o cuenta regresiva).
  - Eliges la tecla/secuencia ESCRIBIÉNDOLA o CAPTURÁNDOLA (botón Capturar).
  - Acción: una sola pulsación, o repetir cada N segundos.
  - Envía a la ventana que tenga el foco.

Requisitos:
    pip install keyboard

Uso:
    python auto_keyboard.py     (córrelo como Administrador)
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
from datetime import datetime, timedelta

try:
    import keyboard
except ImportError:
    keyboard = None


class AutoKeyboardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Auto Keyboard")
        self.root.resizable(False, False)

        self._stop_event = threading.Event()
        self._worker = None
        self._sent_count = 0

        self._build_ui()
        self._register_global_hotkey()

    # ---------- UI ----------
    def _build_ui(self):
        pad = {"padx": 8, "pady": 4}
        frm = ttk.Frame(self.root, padding=12)
        frm.grid()

        # Secuencia de teclas + botón capturar
        ttk.Label(frm, text="Teclas a enviar:").grid(row=0, column=0, sticky="w", **pad)
        self.keys_var = tk.StringVar(value="enter")
        self.keys_entry = ttk.Entry(frm, textvariable=self.keys_var, width=26)
        self.keys_entry.grid(row=0, column=1, sticky="w", **pad)
        self.capture_btn = ttk.Button(frm, text="🎯 Capturar", command=self.start_capture)
        self.capture_btn.grid(row=0, column=2, sticky="w", **pad)

        ttk.Label(frm, text="Escribe o captura. Ej: enter  |  1 2 3 enter  |  f5  |  ctrl+c").grid(
            row=1, column=0, columnspan=3, sticky="w", padx=8)
        clear_btn = ttk.Button(frm, text="Limpiar", width=8, command=lambda: self.keys_var.set(""))
        clear_btn.grid(row=1, column=2, sticky="e", padx=8)

        # Pausa entre teclas
        ttk.Label(frm, text="Pausa entre teclas (seg):").grid(row=2, column=0, sticky="w", **pad)
        self.seqdelay_var = tk.DoubleVar(value=0.1)
        ttk.Entry(frm, textvariable=self.seqdelay_var, width=10).grid(row=2, column=1, sticky="w", **pad)

        # --- TRIGGER ---
        trig = ttk.LabelFrame(frm, text="¿Cuándo dispara?", padding=8)
        trig.grid(row=3, column=0, columnspan=3, sticky="ew", **pad)

        self.trigger_var = tk.StringVar(value="hora")
        ttk.Radiobutton(trig, text="A esta hora (HH:MM:SS):", variable=self.trigger_var,
                        value="hora").grid(row=0, column=0, sticky="w")
        self.time_var = tk.StringVar(value=datetime.now().strftime("%H:%M:%S"))
        ttk.Entry(trig, textvariable=self.time_var, width=12).grid(row=0, column=1, sticky="w")

        ttk.Radiobutton(trig, text="Cuenta regresiva (seg):", variable=self.trigger_var,
                        value="countdown").grid(row=1, column=0, sticky="w")
        self.countdown_var = tk.IntVar(value=60)
        ttk.Entry(trig, textvariable=self.countdown_var, width=12).grid(row=1, column=1, sticky="w")

        # --- ACCIÓN ---
        act = ttk.LabelFrame(frm, text="¿Qué hace al disparar?", padding=8)
        act.grid(row=4, column=0, columnspan=3, sticky="ew", **pad)

        self.repeat_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(act, text="Repetir cada N seg (desmarcado = una sola vez)",
                        variable=self.repeat_var).grid(row=0, column=0, columnspan=2, sticky="w")
        ttk.Label(act, text="Intervalo (seg):").grid(row=1, column=0, sticky="w")
        self.interval_var = tk.DoubleVar(value=1.0)
        ttk.Entry(act, textvariable=self.interval_var, width=10).grid(row=1, column=1, sticky="w")

        # Botones
        btns = ttk.Frame(frm)
        btns.grid(row=5, column=0, columnspan=3, pady=(10, 4))
        self.start_btn = ttk.Button(btns, text="Iniciar (F6)", command=self.start)
        self.start_btn.grid(row=0, column=0, padx=6)
        self.stop_btn = ttk.Button(btns, text="Detener (F6)", command=self.stop, state="disabled")
        self.stop_btn.grid(row=0, column=1, padx=6)

        # Estado
        self.status_var = tk.StringVar(value="Listo.")
        ttk.Label(frm, textvariable=self.status_var, foreground="#0a7").grid(
            row=6, column=0, columnspan=3, sticky="w", **pad)

        if keyboard is None:
            self.status_var.set("⚠ Falta librería: ejecuta  pip install keyboard")
            self.start_btn.config(state="disabled")
            self.capture_btn.config(state="disabled")

    # ---------- Captura de tecla ----------
    def start_capture(self):
        if keyboard is None:
            return
        self.capture_btn.config(state="disabled")
        self.keys_entry.config(state="disabled")  # evita que la tecla se escriba doble
        self._set_status("Presiona la tecla o combinación que quieras capturar...")
        threading.Thread(target=self._capture_worker, daemon=True).start()

    def _capture_worker(self):
        hk = None
        try:
            hk = keyboard.read_hotkey(suppress=False)  # devuelve p.ej. 'enter', 'ctrl+c'
        except Exception:
            hk = None
        self.root.after(0, lambda: self._capture_done(hk))

    def _capture_done(self, hk):
        self.keys_entry.config(state="normal")
        self.capture_btn.config(state="normal")
        if hk:
            cur = self.keys_var.get().strip()
            self.keys_var.set((cur + " " + hk).strip())
            self._set_status(f"Capturado: {hk}")
        else:
            self._set_status("No se capturó ninguna tecla.")

    # ---------- Hotkey global ----------
    def _register_global_hotkey(self):
        if keyboard is None:
            return
        try:
            keyboard.add_hotkey("f6", self.toggle)
        except Exception:
            pass

    def toggle(self):
        if self._worker and self._worker.is_alive():
            self.stop()
        else:
            self.start()

    # ---------- Lógica ----------
    def start(self):
        if keyboard is None:
            return
        if self._worker and self._worker.is_alive():
            return

        tokens = self.keys_var.get().split()
        if not tokens:
            messagebox.showerror("Error", "Especifica o captura al menos una tecla.")
            return

        self._stop_event.clear()
        self._sent_count = 0
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")

        self._worker = threading.Thread(target=self._run, daemon=True)
        self._worker.start()

    def stop(self):
        self._stop_event.set()
        self._set_status("Detenido.")
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")

    def _run(self):
        try:
            tokens = self.keys_var.get().split()
            seq_delay = max(0.0, float(self.seqdelay_var.get()))

            if self.trigger_var.get() == "hora":
                self._wait_until_clock(self.time_var.get())
            else:
                self._wait(float(self.countdown_var.get()), prefix="Cuenta regresiva")
            if self._stop_event.is_set():
                return

            if self.repeat_var.get():
                interval = max(0.01, float(self.interval_var.get()))
                while not self._stop_event.is_set():
                    self._fire(tokens, seq_delay)
                    self._wait(interval)
            else:
                self._fire(tokens, seq_delay)
                self._set_status(f"Enviado ({self._sent_count} pulsaciones). Fin.")
        except Exception as e:
            self._set_status(f"Error: {e}")
        finally:
            self.root.after(0, lambda: (
                self.start_btn.config(state="normal"),
                self.stop_btn.config(state="disabled"),
            ))

    def _fire(self, tokens, seq_delay):
        for tok in tokens:
            if self._stop_event.is_set():
                return
            keyboard.press_and_release(tok)
            self._sent_count += 1
            self._set_status(f"Enviando '{tok}'... total: {self._sent_count}")
            if seq_delay > 0:
                time.sleep(seq_delay)

    # ---------- Utilidades ----------
    def _wait(self, seconds, prefix=None):
        end = time.time() + seconds
        while time.time() < end:
            if self._stop_event.is_set():
                return
            if prefix:
                self._set_status(f"{prefix}: {max(0, int(end - time.time()))}s")
            time.sleep(0.1)

    def _wait_until_clock(self, hhmmss):
        try:
            h, m, s = [int(x) for x in hhmmss.split(":")]
        except ValueError:
            self._set_status("Formato inválido. Usa HH:MM:SS")
            self._stop_event.set()
            return
        now = datetime.now()
        target = now.replace(hour=h, minute=m, second=s, microsecond=0)
        if target <= now:
            target += timedelta(days=1)
        while datetime.now() < target:
            if self._stop_event.is_set():
                return
            restante = str(target - datetime.now()).split(".")[0]
            self._set_status(f"Esperando {hhmmss} — faltan {restante}")
            time.sleep(0.2)

    def _set_status(self, text):
        self.root.after(0, lambda: self.status_var.set(text))


if __name__ == "__main__":
    root = tk.Tk()
    AutoKeyboardApp(root)
    root.mainloop()
