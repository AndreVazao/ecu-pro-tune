from __future__ import annotations

import json
import os
import tempfile
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, simpledialog

import ttkbootstrap as ttk
from ttkbootstrap.constants import BOTH, LEFT, RIGHT, X, Y

from src.tuning.validators import clamp, validate_numeric_map, validate_map_name
from src.utils.paths import MAPS_DIR


class MapEditor(ttk.Frame):
    def __init__(self, parent) -> None:
        super().__init__(parent, padding=10)
        self.values: list[float] = []
        self.entries: list[ttk.Entry] = []
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=X, pady=(0, 8))
        ttk.Button(toolbar, text="Novo", bootstyle="secondary", command=self.new_map).pack(side=LEFT, padx=3)
        ttk.Button(toolbar, text="Validar", bootstyle="warning", command=self.validate).pack(side=LEFT, padx=3)
        ttk.Button(toolbar, text="Aplicar limites", bootstyle="info", command=self.clamp_values).pack(side=LEFT, padx=3)
        ttk.Button(toolbar, text="Guardar mapa", bootstyle="success", command=self.save_map_dialog).pack(side=LEFT, padx=3)
        self.status = ttk.Label(self, text="Mapa vazio.", bootstyle="secondary")
        self.status.pack(fill=X, pady=4)
        body = ttk.Frame(self)
        body.pack(fill=BOTH, expand=True)
        self.canvas = tk.Canvas(body, highlightthickness=0, bg="#111820")
        self.scroll = ttk.Scrollbar(body, orient="vertical", command=self.canvas.yview)
        self.inner = ttk.Frame(self.canvas)
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scroll.set)
        self.canvas.pack(side=LEFT, fill=BOTH, expand=True)
        self.scroll.pack(side=RIGHT, fill=Y)
        self.new_map()

    def set_values(self, values: list[float]) -> None:
        self.new_map(len(values))
        for entry, value in zip(self.entries, values):
            entry.delete(0, "end")
            entry.insert(0, f"{value:g}")
        self.status.configure(text="Mapa carregado localmente; sem operação ECU.")

    def new_map(self, count: int = 32) -> None:
        for child in self.inner.winfo_children():
            child.destroy()
        self.entries.clear()
        self.values = [0.0] * count
        for index, value in enumerate(self.values):
            row = ttk.Frame(self.inner)
            row.pack(fill=X, pady=2)
            ttk.Label(row, text=f"{index:02d}", width=5).pack(side=LEFT)
            entry = ttk.Entry(row, width=18)
            entry.insert(0, str(value))
            entry.pack(side=LEFT)
            self.entries.append(entry)

    def read_values(self) -> list[float]:
        return [float(entry.get().replace(",", ".")) for entry in self.entries]

    def clamp_values(self) -> None:
        try:
            values = [clamp(value, -100.0, 100.0) for value in self.read_values()]
        except ValueError:
            self.status.configure(
                text="Não foi possível aplicar limites: introduz apenas valores numéricos finitos."
            )
            return

        for entry, value in zip(self.entries, values):
            entry.delete(0, "end")
            entry.insert(0, f"{value:.3f}")
        self.status.configure(text="Limites aplicados: -100 .. +100.")

    def validate(self) -> bool:
        try:
            ok, message = validate_numeric_map(self.read_values(), -100.0, 100.0)
        except (ValueError, OverflowError):
            ok, message = False, "Existem valores não numéricos ou inválidos."
        self.status.configure(text=message)
        return ok

    @staticmethod
    def save_values(values: list[float], name: str, maps_dir: Path) -> Path:
        valid_name, reason = validate_map_name(name)
        if not valid_name:
            raise ValueError(reason)
        valid_values, reason = validate_numeric_map(values, -100.0, 100.0)
        if not valid_values:
            raise ValueError(reason)

        maps_dir = Path(maps_dir)
        maps_dir.mkdir(parents=True, exist_ok=True)
        target = maps_dir / f"{name.strip()}.json"
        payload = json.dumps({"values": values}, indent=2, ensure_ascii=False, allow_nan=False)
        temp_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", newline="\n",
                dir=maps_dir, prefix=".map-save-", suffix=".tmp", delete=False
            ) as handle:
                handle.write(payload)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
                temp_path = Path(handle.name)
            # Atomic publication without overwrite: hard-link fails if target already exists.
            os.link(temp_path, target)
            return target
        except FileExistsError as exc:
            raise FileExistsError(f"Já existe um mapa com o nome '{name.strip()}'.") from exc
        finally:
            if temp_path is not None:
                try:
                    temp_path.unlink(missing_ok=True)
                except OSError:
                    pass

    def save_map_dialog(self) -> None:
        name = simpledialog.askstring("Guardar mapa", "Nome do mapa (sem extensão):", parent=self)
        if name is None:
            return
        try:
            values = self.read_values()
            target = self.save_values(values, name, MAPS_DIR)
        except (ValueError, FileExistsError, OSError) as exc:
            self.status.configure(text=f"Não foi possível guardar: {exc}")
            messagebox.showerror("Guardar mapa", str(exc), parent=self)
            return
        self.status.configure(text=f"Mapa guardado localmente: {target.name}")
        messagebox.showinfo(
            "Mapa guardado",
            f"Mapa guardado em\n{target}\n\nEsta operação guarda apenas um ficheiro local. Não escreve na ECU.",
            parent=self,
        )

    def export_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps({"values": self.read_values()}, indent=2, allow_nan=False),
            encoding="utf-8",
        )
        self.status.configure(text=f"Guardado: {path.name}")
