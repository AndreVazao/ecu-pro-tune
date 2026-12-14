from __future__ import annotations
import random
import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import BOTH, LEFT, RIGHT, X

from src.core.ecu_manager import ECUManager
from src.core.profile_manager import ProfileManager
from src.core.rollback_manager import RollbackManager
from src.core.map_library import MapLibrary
from src.tuning.live_graphs import LiveGraph
from src.tuning.map_editor import MapEditor
from src.utils.paths import MAPS_DIR

class TuningPanel(ttk.Frame):
    def __init__(self, parent, sound_manager, log) -> None:
        super().__init__(parent, padding=10)
        self.sound = sound_manager
        self.log = log
        self.ecu = ECUManager()
        self.profiles = ProfileManager()
        self.rollback = RollbackManager()
        self.map_library = MapLibrary()
        self.selected_profile = tk.StringVar()
        self.build()

    def build(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=X, pady=(0, 8))
        ttk.Label(top, text="Perfil", bootstyle="secondary").pack(side=LEFT, padx=(0, 6))
        self.combo = ttk.Combobox(top, textvariable=self.selected_profile, state="readonly")
        self.combo.pack(side=LEFT, fill=X, expand=True)
        ttk.Button(top, text="Atualizar", bootstyle="secondary", command=self.refresh_profiles).pack(side=LEFT, padx=5)
        ttk.Button(top, text="Carregar", bootstyle="info", command=self.load_profile).pack(side=LEFT, padx=5)
        ttk.Button(top, text="Backup", bootstyle="warning", command=self.backup_profile).pack(side=LEFT, padx=5)
        ttk.Button(top, text="Biblioteca de mapas", bootstyle="success", command=self.open_map_library).pack(side=LEFT, padx=5)

        splitter = ttk.Panedwindow(self, orient="horizontal")
        splitter.pack(fill=BOTH, expand=True)
        left = ttk.Frame(splitter, padding=6)
        right = ttk.Frame(splitter, padding=6)
        splitter.add(left, weight=1)
        splitter.add(right, weight=2)

        self.map_editor = MapEditor(left)
        self.map_editor.pack(fill=BOTH, expand=True)
        self.graph = LiveGraph(right)
        self.refresh_profiles()

    def open_map_library(self) -> None:
        names = self.map_library.list_maps()
        if not names:
            messagebox.showinfo("Biblioteca de mapas", "Não existem mapas locais válidos.", parent=self)
            return
        dialog = tk.Toplevel(self)
        dialog.title("Biblioteca de mapas locais")
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        dialog.geometry("360x320")
        ttk.Label(dialog, text="Selecciona um mapa local para carregar:").pack(fill=X, padx=10, pady=(10, 4))
        listing = tk.Listbox(dialog, exportselection=False)
        listing.pack(fill=BOTH, expand=True, padx=10, pady=5)
        for name in names:
            listing.insert("end", name)
        listing.selection_set(0)
        def load_selected() -> None:
            selection = listing.curselection()
            if not selection:
                messagebox.showwarning("Biblioteca de mapas", "Selecciona um mapa.", parent=dialog)
                return
            name = names[selection[0]]
            try:
                values = self.map_library.load_map(name)
            except (OSError, ValueError) as exc:
                messagebox.showerror("Carregar mapa", f"Não foi possível carregar '{name}':\n{exc}", parent=dialog)
                return
            self.map_editor.set_values(values)
            self.log.info("Mapa local carregado no editor: %s (sem operação ECU)", name)
            dialog.destroy()
        footer = ttk.Frame(dialog)
        footer.pack(fill=X, padx=10, pady=10)
        ttk.Button(footer, text="Carregar no editor", bootstyle="success", command=load_selected).pack(side=LEFT)
        ttk.Button(footer, text="Cancelar", bootstyle="secondary", command=dialog.destroy).pack(side=RIGHT)

    def refresh_profiles(self) -> None:
        profiles = self.profiles.list_config_profiles()
        self.combo["values"] = profiles
        if profiles and not self.selected_profile.get():
            self.selected_profile.set(profiles[0])

    def load_profile(self) -> None:
        name = self.selected_profile.get()
        if not name:
            return
        try:
            self.ecu.load_profile(name)
            map_filename, arrays = self.ecu.resolve_profile_map(name)
            if len(arrays) != 1:
                raise ValueError(
                    f"O mapa '{map_filename}' contém {len(arrays)} tabelas numéricas; "
                    "a selecção da tabela ainda não está definida no perfil."
                )
            map_values = next(iter(arrays.values()))
            self.map_editor.set_values(map_values)
            self.log.info(
                "Perfil carregado localmente: %s; mapa: %s (sem operação ECU)",
                name,
                map_filename,
            )
            self.sound.play_profile_load()
            for _ in range(12):
                self.graph.update(random.uniform(0, 100))
        except Exception as exc:
            self.log.exception("Erro a carregar perfil: %s", exc)
            self.sound.play_error()
            messagebox.showerror(
                "Carregar perfil",
                f"Não foi possível carregar o perfil localmente:\\n{exc}",
                parent=self,
            )

    def backup_profile(self) -> None:
        name = self.selected_profile.get()
        if not name:
            return
        target = self.rollback.backup_config_profile(name)
        if target:
            self.log.info(
                "Snapshot do template criado; restauro será guardado como perfil do utilizador: %s",
                target,
            )
        else:
            self.log.warning("Não foi possível criar snapshot para o perfil selecionado: %s", name)

    def save_map(self) -> None:
        if not self.map_editor.validate():
            return
        path = MAPS_DIR / "edited_map.json"
        self.map_editor.export_json(path)
        self.log.info("Mapa guardado: %s", path)
