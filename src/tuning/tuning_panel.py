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
    """Local profile/map tools; backup restore never writes bundled templates."""

    def __init__(self, parent, sound_manager, log) -> None:
        super().__init__(parent, padding=10)
        self.sound = sound_manager
        self.log = log
        self.ecu = ECUManager()
        self.profiles = ProfileManager()
        self.rollback = RollbackManager()
        self.map_library = MapLibrary()
        self.selected_profile = tk.StringVar()
        self._profile_choices: dict[str, tuple[bool, str]] = {}
        self.build()

    def build(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill=X, pady=(0, 8))
        ttk.Label(top, text="Perfil", bootstyle="secondary").pack(side=LEFT, padx=(0, 6))
        self.combo = ttk.Combobox(top, textvariable=self.selected_profile, state="readonly")
        self.combo.pack(side=LEFT, fill=X, expand=True)
        ttk.Button(
            top, text="Atualizar", bootstyle="secondary", command=self.refresh_profiles
        ).pack(side=LEFT, padx=5)
        ttk.Button(top, text="Carregar", bootstyle="info", command=self.load_profile).pack(
            side=LEFT, padx=5
        )
        ttk.Button(
            top, text="Backup", bootstyle="warning", command=self.backup_profile
        ).pack(side=LEFT, padx=5)
        ttk.Button(
            top, text="Restaurar", bootstyle="danger", command=self.open_restore_dialog
        ).pack(side=LEFT, padx=5)
        ttk.Button(
            top, text="Biblioteca de mapas", bootstyle="success", command=self.open_map_library
        ).pack(side=LEFT, padx=5)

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
        previous = self.selected_profile.get()
        self._profile_choices = {}
        for filename in self.profiles.list_config_profiles():
            label = f"Template · {filename}"
            self._profile_choices[label] = (False, filename)
        for name in self.profiles.list_saved_profiles():
            label = f"Utilizador · {name}"
            self._profile_choices[label] = (True, f"{name}.json")

        labels = sorted(self._profile_choices, key=str.casefold)
        self.combo["values"] = labels
        if previous in self._profile_choices:
            self.selected_profile.set(previous)
        elif labels:
            self.selected_profile.set(labels[0])
        else:
            self.selected_profile.set("")

    def _selected_profile_source(self) -> tuple[bool, str] | None:
        return self._profile_choices.get(self.selected_profile.get())

    def load_profile(self) -> None:
        selected = self._selected_profile_source()
        if selected is None:
            return
        user_owned, filename = selected
        try:
            profile_data = self.ecu.load_profile(filename, user_owned=user_owned)
            if "map" in profile_data:
                map_filename, arrays = self.ecu.resolve_profile_map(
                    filename, user_owned=user_owned
                )
                if len(arrays) != 1:
                    raise ValueError(
                        f"O mapa '{map_filename}' contém {len(arrays)} tabelas numéricas; "
                        "a selecção da tabela ainda não está definida no perfil."
                    )
            else:
                # Legacy profiles without an explicit map may still contain
                # inline numeric arrays.
                arrays = self.ecu.list_numeric_arrays(
                    filename, user_owned=user_owned
                )

            if not arrays:
                raise ValueError("O perfil não contém arrays numéricos válidos.")
            first = next(iter(arrays.values()))
            self.map_editor.new_map(len(first))
            for entry, value in zip(self.map_editor.entries, first):
                entry.delete(0, "end")
                entry.insert(0, str(value))
            self.log.info(
                "Perfil local carregado (%s): %s",
                "utilizador" if user_owned else "template",
                filename,
            )
            self.sound.play_profile_load()
            for _ in range(12):
                self.graph.update(random.uniform(0, 100))
        except Exception as exc:
            self.log.exception("Erro a carregar perfil: %s", exc)
            self.sound.play_error()
            messagebox.showerror(
                "Erro ao carregar perfil",
                f"Não foi possível carregar {filename}.\\n\\n{exc}",
                parent=self.winfo_toplevel(),
            )

    def backup_profile(self) -> None:
        selected = self._selected_profile_source()
        if selected is None:
            messagebox.showinfo(
                "Backup", "Seleciona primeiro um perfil ou template.", parent=self
            )
            return
        user_owned, filename = selected
        try:
            target = (
                self.rollback.backup_profile(filename)
                if user_owned
                else self.rollback.backup_config_profile(filename)
            )
            if target:
                self.log.info("Backup local criado: %s", target)
                messagebox.showinfo(
                    "Backup criado",
                    f"Cópia de segurança criada:\n{target.name}\n\n"
                    "O restauro cria um perfil do utilizador e nunca altera o template.",
                    parent=self.winfo_toplevel(),
                )
            else:
                messagebox.showwarning(
                    "Backup indisponível",
                    "O ficheiro seleccionado já não existe na sua localização.",
                    parent=self.winfo_toplevel(),
                )
        except (OSError, ValueError, RuntimeError) as exc:
            self.log.exception("Falha ao criar backup: %s", exc)
            messagebox.showerror("Erro de backup", str(exc), parent=self.winfo_toplevel())

    def open_restore_dialog(self) -> None:
        backups = self.rollback.list_backups()
        if not backups:
            messagebox.showinfo(
                "Restaurar perfil",
                "Ainda não existem cópias de segurança disponíveis.",
                parent=self.winfo_toplevel(),
            )
            return

        dialog = tk.Toplevel(self.winfo_toplevel())
        dialog.title("Restaurar perfil — cópias locais")
        dialog.geometry("760x440")
        dialog.minsize(620, 360)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        ttk.Label(
            dialog,
            text="Selecciona a cópia de segurança",
            font=("Segoe UI", 13, "bold"),
        ).pack(anchor="w", padx=16, pady=(16, 4))
        ttk.Label(
            dialog,
            text=(
                "O restauro cria um perfil em runtime/profiles. "
                "Os templates distribuídos em configs nunca são alterados."
            ),
            wraplength=700,
        ).pack(anchor="w", padx=16, pady=(0, 10))

        body = ttk.Frame(dialog, padding=(16, 0))
        body.pack(fill=BOTH, expand=True)
        body.columnconfigure(0, weight=1)
        body.rowconfigure(0, weight=1)

        listing = tk.Listbox(body, exportselection=False, height=12)
        scrollbar = ttk.Scrollbar(body, orient="vertical", command=listing.yview)
        listing.configure(yscrollcommand=scrollbar.set)
        listing.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        for filename in backups:
            listing.insert(tk.END, filename)

        preview = tk.StringVar(value="Selecciona uma cópia para ver o destino.")
        ttk.Label(
            dialog, textvariable=preview, wraplength=710, justify="left"
        ).pack(fill=X, padx=16, pady=10)

        actions = ttk.Frame(dialog, padding=(16, 0, 16, 16))
        actions.pack(fill=X)
        restore_button = ttk.Button(
            actions, text="RESTAURAR SELECCIONADO", bootstyle="danger", state="disabled"
        )
        restore_button.pack(side=LEFT)
        ttk.Button(actions, text="FECHAR", command=dialog.destroy).pack(side=RIGHT)

        def selected_backup() -> str | None:
            selection = listing.curselection()
            return backups[selection[0]] if selection else None

        def update_preview(_event=None) -> None:
            filename = selected_backup()
            if filename is None:
                restore_button.configure(state="disabled")
                preview.set("Selecciona uma cópia para ver o destino.")
                return
            try:
                target = self.rollback.get_restore_target(filename)
                if target is None:
                    restore_button.configure(state="disabled")
                    preview.set("A cópia seleccionada já não existe.")
                    return
                template_exists = (self.rollback.configs_dir / target.name).is_file()
                exists_text = (
                    "Já existe um perfil do utilizador com este nome; será necessária "
                    "confirmação explícita para o substituir."
                    if target.exists()
                    else "Será criado um novo perfil do utilizador."
                )
                template_text = (
                    "Existe um template distribuído com o mesmo nome; esse template "
                    "permanecerá intacto."
                    if template_exists
                    else "Não existe template distribuído com este nome."
                )
                preview.set(
                    f"Destino: {target}\n{exists_text}\n{template_text}"
                )
                restore_button.configure(state="normal")
            except (OSError, ValueError) as exc:
                preview.set(f"Backup inválido: {exc}")
                restore_button.configure(state="disabled")

        def restore_selected() -> None:
            filename = selected_backup()
            if filename is None:
                return
            try:
                target = self.rollback.get_restore_target(filename)
                if target is None:
                    raise FileNotFoundError("A cópia de segurança deixou de existir.")
                overwrite = target.exists()
                if overwrite:
                    prompt = (
                        f"Já existe um perfil do utilizador:\n{target}\n\n"
                        "Queres substituí-lo pelo conteúdo desta cópia?\n\n"
                        "Esta operação não altera qualquer template em configs/."
                    )
                    title = "Confirmar substituição"
                else:
                    prompt = (
                        f"Será criado o seguinte perfil:\n{target}\n\n"
                        "O template distribuído, se existir, não será alterado. "
                        "Continuar?"
                    )
                    title = "Confirmar restauro"
                if not messagebox.askyesno(
                    title, prompt, parent=dialog, icon="warning"
                ):
                    return

                restored = self.rollback.restore_backup(
                    filename, overwrite=overwrite
                )
                if restored is None:
                    raise FileNotFoundError("A cópia de segurança deixou de existir.")
                self.log.info("Perfil restaurado localmente: %s", restored)
                self.refresh_profiles()
                restored_label = f"Utilizador · {restored.stem}"
                if restored_label in self._profile_choices:
                    self.selected_profile.set(restored_label)
                messagebox.showinfo(
                    "Restauro concluído",
                    f"Perfil restaurado com sucesso:\n{restored}\n\n"
                    "O perfil está disponível como perfil do utilizador. "
                    "Nenhuma operação ECU foi executada.",
                    parent=dialog,
                )
                dialog.destroy()
            except FileExistsError as exc:
                messagebox.showerror(
                    "Perfil já existente",
                    f"{exc}\n\nActualiza a lista e confirma novamente a substituição.",
                    parent=dialog,
                )
                update_preview()
            except (OSError, ValueError, RuntimeError) as exc:
                self.log.exception("Falha ao restaurar backup: %s", exc)
                messagebox.showerror("Restauro não concluído", str(exc), parent=dialog)

        listing.bind("<<ListboxSelect>>", update_preview)
        restore_button.configure(command=restore_selected)
        listing.selection_set(0)
        update_preview()
        dialog.focus_set()

    def save_map(self) -> None:
        if not self.map_editor.validate():
            return
        path = MAPS_DIR / "edited_map.json"
        self.map_editor.export_json(path)
        self.log.info("Mapa guardado: %s", path)
