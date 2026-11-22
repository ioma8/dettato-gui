"""Small desktop interface for audio-to-MIDI conversion."""
from __future__ import annotations

import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .pipeline import Dettato, default_device


def main():
    root = tk.Tk()
    root.title("Dettato — Audio to MIDI")
    root.resizable(False, False)
    selected = tk.StringVar()
    status = tk.StringVar(value="Choose an MP3 or WAV file.")
    log = None

    def write_log(message):
        log.configure(state="normal")
        log.insert("end", message + "\n")
        log.see("end")
        log.configure(state="disabled")

    def browse():
        path = filedialog.askopenfilename(filetypes=[("Audio files", "*.mp3 *.wav"), ("All files", "*.*")])
        if path:
            selected.set(path)
            status.set("Ready to convert.")

    def convert():
        source = Path(selected.get())
        if not source.is_file():
            messagebox.showerror("Choose a file", "Select an existing MP3 or WAV file first.")
            return
        proceed.config(state="disabled")
        status.set("Loading models and converting… This may take a few minutes on CPU.")
        progress.start(12)
        write_log(f"Starting conversion: {source}")

        def work():
            try:
                device = default_device()
                root.after(0, lambda: write_log(f"Loading models on {device.upper()} (first run downloads model weights)…"))
                started = time.time()
                model = Dettato.from_pretrained(device)
                root.after(0, lambda: write_log(f"Models ready in {time.time() - started:.0f}s; transcribing…"))
                result = model.transcribe(str(source))
                folder = source.parent / source.stem
                result.save_midi(str(folder / f"{source.stem}.mid"))
                output = folder / f"{source.stem}.mid"
                root.after(0, lambda: write_log(f"Finished in {time.time() - started:.0f}s"))
                root.after(0, lambda: write_log(f"MIDI saved: {output}"))
                root.after(0, lambda: status.set(f"Done: {output}"))
            except Exception as error:  # noqa: BLE001
                root.after(0, lambda: write_log(f"ERROR: {error!r}"))
                root.after(0, lambda: messagebox.showerror("Conversion failed", str(error)))
                root.after(0, lambda: status.set("Conversion failed."))
            finally:
                root.after(0, progress.stop)
                root.after(0, lambda: proceed.config(state="normal"))

        threading.Thread(target=work, daemon=True).start()

    frame = ttk.Frame(root, padding=16)
    frame.grid(sticky="nsew")
    ttk.Label(frame, text="Audio file").grid(row=0, column=0, sticky="w")
    ttk.Entry(frame, textvariable=selected, width=54).grid(row=1, column=0, padx=(0, 8), pady=8)
    ttk.Button(frame, text="Browse…", command=browse).grid(row=1, column=1)
    proceed = ttk.Button(frame, text="Proceed", command=convert)
    proceed.grid(row=2, column=1, sticky="e", pady=(0, 8))
    progress = ttk.Progressbar(frame, mode="indeterminate", length=440)
    progress.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(0, 8))
    ttk.Label(frame, textvariable=status, wraplength=440).grid(row=4, column=0, columnspan=2, sticky="w")
    ttk.Label(frame, text="Log").grid(row=5, column=0, columnspan=2, sticky="w", pady=(12, 2))
    log = tk.Text(frame, height=10, width=62, state="disabled", wrap="word")
    log.grid(row=6, column=0, columnspan=2, sticky="ew")
    root.mainloop()


if __name__ == "__main__":
    main()
