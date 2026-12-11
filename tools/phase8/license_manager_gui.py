"""Windows graphical interface for the existing local MobiCore authority."""

import argparse
from contextlib import closing
from datetime import datetime
import json
import os
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import time
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from cryptography.exceptions import InvalidSignature

if not getattr(sys, "frozen", False):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase7"))
import license_manager_pro as core


TITLE = "Corp. MobiCore License Manager Pro"
BG, NAV, SURFACE = "#090e18", "#10192a", "#121e31"
LINE, TEXT, MUTED = "#253851", "#eaf4ff", "#a5b8ce"
CYAN, BLUE = "#54defa", "#2169eb"
DURATIONS = {"24 horas": 1, "3 días": 3, "7 días": 7, "15 días": 15, "30 días": 30,
             "90 días": 90, "180 días": 180, "Un año": 365, "Perpetua": None, "Personalizada": "custom"}
SECTIONS = ("Resumen", "Clientes", "Dispositivos", "Licencias", "Autoridades",
            "Historial", "Copias de seguridad", "Configuración")
EXPECTED_ERRORS = (ValueError, TypeError, KeyError, sqlite3.Error, OSError, InvalidSignature)


def local_date(value):
    if value is None:
        return "Sin vencimiento"
    return datetime.fromtimestamp(value).strftime("%d/%m/%Y %H:%M")


def license_state(claims, revoked_at, now):
    if revoked_at is not None:
        return "Revocada"
    if now < claims["nbf"]:
        return "Programada"
    if claims["exp"] is not None and now >= claims["exp"]:
        return "Vencida"
    return "Perpetua" if claims["exp"] is None else "Vigente"


class Manager:
    def __init__(self, root, database):
        self.root = root
        self.path = database
        self.db = core.open_store(database)
        self.page = None
        self.nav = {}
        self.selected_row = None
        root.title(TITLE)
        root.geometry("1210x748")
        root.minsize(945, 600)
        root.configure(background=BG)
        logo = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2])) / "artifacts" / "mobicore.ico"
        if logo.is_file() and os.name == "nt":
            root.iconbitmap(str(logo))
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.style()

        outside = tk.Frame(root, background=BG)
        outside.pack(fill="both", expand=True)
        sidebar = tk.Frame(outside, width=223, background=NAV, highlightthickness=1, highlightbackground=LINE)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        self.text(sidebar, "CORP. MOBICORE", 15, CYAN, NAV, "bold").pack(anchor="w", padx=20, pady=(27, 2))
        self.text(sidebar, "License Manager Pro", 11, TEXT, NAV).pack(anchor="w", padx=20, pady=(0, 31))
        for section in SECTIONS:
            button = tk.Button(sidebar, text=section, anchor="w", relief="flat", borderwidth=0,
                               foreground=MUTED, background=NAV, activeforeground=TEXT, activebackground=SURFACE,
                               font=("Segoe UI", 11), padx=14, pady=9, cursor="hand2",
                               command=lambda name=section: self.show(name))
            button.pack(fill="x", padx=9, pady=2)
            self.nav[section] = button
        self.text(sidebar, "Almacén local · Ed25519", 9, MUTED, NAV).pack(side="bottom", anchor="w", padx=20, pady=20)

        self.main = ttk.Frame(outside, padding=(27, 24))
        self.main.pack(side="left", fill="both", expand=True)
        self.note = tk.StringVar(value="Almacén SQLite abierto")
        tk.Label(self.main, textvariable=self.note, bg=BG, fg=MUTED, anchor="w",
                 font=("Segoe UI", 9)).pack(side="bottom", fill="x", pady=(10, 0))
        self.show("Resumen")

    @staticmethod
    def text(parent, caption, size=11, color=TEXT, background=BG, weight="normal"):
        return tk.Label(parent, text=caption, fg=color, bg=background, anchor="w", justify="left",
                        font=("Segoe UI", size, weight))

    def style(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("TButton", background=SURFACE, foreground=TEXT, padding=(12, 8),
                        bordercolor=LINE, focusthickness=2, focuscolor=CYAN, font=("Segoe UI", 10))
        style.map("TButton", background=[("active", "#233b58")], foreground=[("active", TEXT)])
        style.configure("Primary.TButton", background=BLUE, foreground="#ffffff", bordercolor=BLUE)
        style.map("Primary.TButton", background=[("active", "#327cff")])
        style.configure("Treeview", background=SURFACE, fieldbackground=SURFACE, foreground=TEXT,
                        rowheight=32, bordercolor=LINE, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background=NAV, foreground=MUTED, padding=(9, 8),
                        font=("Segoe UI", 10, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#2468c8")], foreground=[("selected", "#ffffff")])
        style.configure("TEntry", fieldbackground=SURFACE, foreground=TEXT, insertcolor=TEXT, padding=7)
        style.configure("TCombobox", fieldbackground=SURFACE, foreground=TEXT, padding=7,
                        background=SURFACE, bordercolor=LINE, arrowcolor=CYAN)
        style.map("TCombobox", fieldbackground=[("readonly", SURFACE)], foreground=[("readonly", TEXT)])
        self.root.option_add("*TCombobox*Listbox.background", SURFACE)
        self.root.option_add("*TCombobox*Listbox.foreground", TEXT)

    def close(self):
        self.db.close()
        self.root.destroy()

    def checked(self, action):
        try:
            return action()
        except EXPECTED_ERRORS as problem:
            messagebox.showerror("No se completó la operación", str(problem) or "Firma inválida", parent=self.root)
            return None

    def show(self, section):
        self.section = section
        if self.page is not None:
            self.page.destroy()
        self.page = ttk.Frame(self.main)
        self.page.pack(fill="both", expand=True)
        self.selected_row = None
        for name, button in self.nav.items():
            button.configure(background="#162e4a" if name == section else NAV,
                             foreground=CYAN if name == section else MUTED)
        self.text(self.page, section, 25, weight="bold").pack(anchor="w", pady=(0, 14))
        pages = dict(zip(SECTIONS, (self.overview, self.clients, self.devices, self.licenses,
                                    self.authorities, self.history, self.backups, self.settings)))
        self.checked(pages[section])

    def done(self, text):
        self.note.set(text)
        self.show(self.section)

    def actions(self, *buttons):
        bar = ttk.Frame(self.page)
        bar.pack(fill="x", pady=(0, 12))
        for title, action in buttons:
            style = "Primary.TButton" if title in {"Emitir", "Registrar cliente", "Nueva autoridad"} else "TButton"
            ttk.Button(bar, text=title, style=style, command=lambda fn=action: self.checked(fn)).pack(side="left", padx=(0, 8))

    def table(self, headings, rows, empty):
        panel = ttk.Frame(self.page)
        panel.pack(fill="both", expand=True)
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(0, weight=1)
        keys = tuple(f"c{index}" for index in range(len(headings)))
        table = ttk.Treeview(panel, columns=keys, show="headings", selectmode="browse")
        table.grid(row=0, column=0, sticky="nsew")
        vertical = ttk.Scrollbar(panel, orient="vertical", command=table.yview)
        horizontal = ttk.Scrollbar(panel, orient="horizontal", command=table.xview)
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        table.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        for name, (label, width) in zip(keys, headings):
            table.heading(name, text=label, anchor="w")
            table.column(name, width=width, minwidth=72, anchor="w")
        table.tag_configure("Vigente", foreground="#90f5cc")
        table.tag_configure("Perpetua", foreground=CYAN)
        table.tag_configure("Revocada", foreground="#ffaaa8")
        table.tag_configure("Vencida", foreground="#ffc98e")
        for row_id, values, state in rows:
            table.insert("", "end", iid=row_id, values=values, tags=(state,))
        if not rows:
            self.text(self.page, empty, 10, MUTED).pack(anchor="w", pady=(9, 0))
        table.bind("<<TreeviewSelect>>", lambda _: self.select(table))

    def select(self, table):
        items = table.selection()
        self.selected_row = items[0] if items else None

    def selected(self):
        if not self.selected_row:
            raise ValueError("Selecciona un registro de la tabla.")
        return self.selected_row

    def form(self, title, fields):
        dialog = tk.Toplevel(self.root, background=BG)
        dialog.title(title)
        dialog.transient(self.root)
        dialog.resizable(False, False)
        panel = ttk.Frame(dialog, padding=19)
        panel.pack(fill="both", expand=True)
        inputs = []
        for label, options, masked in fields:
            ttk.Label(panel, text=label).pack(anchor="w", pady=(4, 4))
            if options:
                control = ttk.Combobox(panel, values=tuple(options), state="readonly", width=47)
                control.current(0)
            else:
                control = ttk.Entry(panel, width=49, show="•" if masked else "")
            control.pack(fill="x", pady=(0, 8))
            inputs.append((control, options, masked))
        result = []

        def finish(_=None):
            result.extend(options[widget.get()] if options else widget.get() if masked else widget.get().strip()
                          for widget, options, masked in inputs)
            dialog.destroy()

        row = ttk.Frame(panel)
        row.pack(fill="x", pady=(7, 0))
        ttk.Button(row, text="Cancelar", command=dialog.destroy).pack(side="right")
        ttk.Button(row, text="Continuar", style="Primary.TButton", command=finish).pack(side="right", padx=8)
        dialog.geometry(f"+{self.root.winfo_rootx() + 180}+{self.root.winfo_rooty() + 120}")
        dialog.bind("<Return>", finish)
        dialog.bind("<Escape>", lambda _: dialog.destroy())
        dialog.grab_set()
        inputs[0][0].focus_set()
        self.root.wait_window(dialog)
        return result or None

    def choices(self, sql, empty):
        values = {f"{label} · {identity}": identity for identity, label in self.db.execute(sql)}
        if not values:
            raise ValueError(empty)
        return values

    def authority_choices(self, all_keys=False):
        clause = "" if all_keys else " WHERE retired_at IS NULL"
        return self.choices("SELECT id,label FROM authorities" + clause + " ORDER BY label", "Crea una autoridad activa primero.")

    def device_choices(self):
        return self.choices("SELECT d.id,c.name || ' / ' || d.label FROM devices d JOIN clients c ON c.id=d.client ORDER BY c.name,d.label",
                            "Registra al menos un dispositivo.")

    def overview(self):
        metrics = ttk.Frame(self.page)
        metrics.pack(fill="x", pady=(0, 18))
        for label, table in (("Clientes", "clients"), ("Dispositivos", "devices"), ("Licencias emitidas", "licenses")):
            amount, = self.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()
            card = tk.Frame(metrics, background=SURFACE, highlightbackground=LINE, highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=(0, 9))
            self.text(card, label, 10, MUTED, SURFACE).pack(anchor="w", padx=15, pady=(10, 0))
            self.text(card, str(amount), 26, CYAN, SURFACE, "bold").pack(anchor="w", padx=15, pady=(0, 10))
        self.text(self.page, "Actividad reciente", 14, weight="bold").pack(anchor="w", pady=(0, 8))
        self.audit_table(7)

    def clients(self):
        self.actions(("Registrar cliente", self.add_client))
        rows = [(i, (label, n, i), "") for i, label, n in self.db.execute(
            "SELECT c.id,c.name,COUNT(d.id) FROM clients c LEFT JOIN devices d ON d.client=c.id GROUP BY c.id ORDER BY c.name")]
        self.table((("Cliente", 242), ("Dispositivos", 118), ("Identificador", 320)), rows, "Registra tu primer cliente.")

    def add_client(self):
        name = simpledialog.askstring("Registrar cliente", "Nombre", parent=self.root)
        if name and name.strip():
            core.add_client(self.db, name.strip(), int(time.time()))
            self.done("Cliente registrado")

    def devices(self):
        self.actions(("Registrar dispositivo", self.add_device))
        rows = [(i, (name, owner, i), "") for i, name, owner in self.db.execute(
            "SELECT d.id,d.label,c.name FROM devices d JOIN clients c ON c.id=d.client ORDER BY d.label")]
        self.table((("Dispositivo", 165), ("Cliente", 165), ("Identificador SHA-256", 490)), rows, "Aún no hay dispositivos.")

    def add_device(self):
        clients = self.choices("SELECT id,name FROM clients ORDER BY name", "Registra un cliente primero.")
        data = self.form("Registrar dispositivo", (("Cliente", clients, False), ("Nombre del dispositivo", None, False),
                                                   ("Identificador SHA-256", None, False)))
        if data:
            client, label, fingerprint = data
            if not label:
                raise ValueError("Introduce un nombre para el dispositivo.")
            core.add_device(self.db, client, fingerprint.lower(), label, int(time.time()))
            self.done("Dispositivo registrado")

    def licenses(self):
        self.actions(("Emitir", self.issue), ("Renovar", lambda: self.issue(self.selected())),
                     ("Revocar", self.revoke), ("Exportar", self.export),
                     ("Importar", lambda: self.verify(True)), ("Verificar", self.verify))
        now = int(time.time())
        rows = []
        for identifier, cert, revoked, client, device, authority in self.db.execute(
            "SELECT l.id,l.certificate,l.revoked_at,c.name,d.label,a.label FROM licenses l "
            "JOIN devices d ON d.id=l.device JOIN clients c ON c.id=d.client JOIN authorities a ON a.id=l.authority "
            "ORDER BY l.rowid DESC"
        ):
            claims, _, _ = core.unpack_certificate(cert)
            state = license_state(claims, revoked, now)
            rows.append((identifier, (client, device, local_date(claims["nbf"]), local_date(claims["exp"]),
                                      state, authority, identifier), state))
        self.table((("Cliente", 112), ("Dispositivo", 108), ("Emitida", 131), ("Vence", 131),
                    ("Estado", 90), ("Autoridad", 120), ("Certificado", 235)), rows, "Aún no hay certificados.")

    def issue(self, renewal=None):
        fields = [("Autoridad activa", self.authority_choices(), False)]
        if renewal is None:
            fields.append(("Dispositivo", self.device_choices(), False))
        fields.extend((("Vigencia", DURATIONS, False), ("Días (si elegiste Personalizada)", None, False),
                       ("Frase de paso de la autoridad", None, True)))
        data = self.form("Renovar licencia" if renewal else "Emitir licencia", fields)
        if data:
            issuer = data[0]
            device = data[1] if renewal is None else None
            days, custom, phrase = data[-3:]
            if days == "custom":
                days = int(custom)
            identifier = core.issue(self.db, issuer, device, days, phrase.encode(), int(time.time()), renewal)
            self.done(f"Certificado registrado · {identifier}")

    def revoke(self):
        identifier = self.selected()
        if messagebox.askyesno("Revocar licencia", "¿Revocar el certificado seleccionado?", parent=self.root):
            core.revoke(self.db, identifier, int(time.time()))
            self.done("Revocación registrada")

    def export(self):
        certificate, = core.require_row(self.db, "SELECT certificate FROM licenses WHERE id=?", self.selected())
        destination = filedialog.asksaveasfilename(parent=self.root, defaultextension=".cert",
                                                   filetypes=[("Certificado Pro", "*.cert")])
        if destination:
            core.export_bytes(core.private_path(Path(destination)), certificate)
            self.done("Certificado exportado")

    def verify(self, import_record=False):
        title = "Importar certificado" if import_record else "Verificar certificado"
        data = self.form(title, (("Autoridad conocida", self.authority_choices(True), False),
                                 ("Dispositivo esperado", self.device_choices(), False)))
        if data:
            source = filedialog.askopenfilename(parent=self.root, filetypes=[("Certificado Pro", "*.cert"), ("Todos", "*.*")])
            if source:
                claims = core.read_certificate(self.db, *data, Path(source), int(time.time()), import_record)
                self.done(f"{'Certificado importado' if import_record else 'Firma y vigencia verificadas'} · {claims['id']}")

    def authorities(self):
        self.actions(("Nueva autoridad", self.new_authority), ("Rotar clave", lambda: self.new_authority(self.selected())),
                     ("Exportar clave pública", self.public_key))
        rows = [(i, (name, "Activa" if retired is None else "Retirada", i), "") for i, name, retired in self.db.execute(
            "SELECT id,label,retired_at FROM authorities ORDER BY label")]
        self.table((("Autoridad", 215), ("Estado", 90), ("Huella Ed25519", 485)), rows, "Crea una autoridad para emitir certificados.")

    def new_authority(self, previous=None):
        data = self.form("Rotar clave" if previous else "Nueva autoridad",
                         (("Nombre de la nueva autoridad", None, False), ("Frase de paso", None, True),
                          ("Repite la frase de paso", None, True)))
        if data:
            name, password, repeat = data
            if not name or not password or password != repeat:
                raise ValueError("Introduce un nombre y confirma una frase de paso válida.")
            now = int(time.time())
            if previous:
                core.rotate_authority(self.db, previous, name, password.encode(), now)
            else:
                core.create_authority(self.db, name, password.encode(), now)
            self.done("Nueva autoridad registrada")

    def public_key(self):
        key, = core.require_row(self.db, "SELECT public_key FROM authorities WHERE id=?", self.selected())
        filename = filedialog.asksaveasfilename(parent=self.root, defaultextension=".ed25519")
        if filename:
            core.export_bytes(Path(filename), key)
            self.done("Clave pública exportada")

    def history(self):
        self.audit_table(1000)

    def audit_table(self, limit):
        names = {"create-authority": "Alta de autoridad", "retire-authority": "Retiro de autoridad",
                 "add-client": "Alta de cliente", "add-device": "Alta de dispositivo", "issue": "Emisión",
                 "renew": "Renovación", "revoke": "Revocación", "import": "Importación"}
        rows = [(str(i), (local_date(when), names.get(event, event), subject), "") for i, event, subject, when in
                self.db.execute("SELECT id,action,subject,performed_at FROM audit ORDER BY id DESC LIMIT ?", (limit,))]
        self.table((("Fecha local", 170), ("Operación", 150), ("Referencia", 480)), rows, "Aún no hay movimientos.")

    def backups(self):
        self.actions(("Crear copia verificada", self.backup), ("Restaurar en otro archivo", self.restore))
        self.text(self.page, "Copia SQLite con verificación de integridad", 13, CYAN).pack(anchor="w", pady=(12, 6))
        self.text(self.page, "La copia incluye las claves privadas cifradas. Conserva la frase de paso.").pack(anchor="w")
        self.text(self.page, "La restauración crea un archivo nuevo y lo abre para su revisión.", color=MUTED).pack(anchor="w", pady=6)

    def backup(self):
        output = filedialog.asksaveasfilename(parent=self.root, defaultextension=".db", initialfile="mobicore-respaldo.db")
        if output:
            core.backup(self.db, Path(output))
            self.done("Copia SQLite creada y verificada")

    def restore(self):
        source = filedialog.askopenfilename(parent=self.root, filetypes=[("Copia SQLite", "*.db"), ("Todos", "*.*")])
        if source:
            output = filedialog.asksaveasfilename(parent=self.root, defaultextension=".db", initialfile="mobicore-restaurado.db")
            if output:
                core.restore(Path(source), Path(output))
                self.replace_store(Path(output))
                self.done("Copia restaurada y abierta")

    def settings(self):
        self.actions(("Cambiar de almacén", self.change_store))
        for label, value in (("Almacén actual", str(self.path)), ("Audiencia", core.AUDIENCE),
                             ("Uso previsto", "Compilaciones configuradas para confiar en tu autoridad Ed25519")):
            self.text(self.page, label, 10, MUTED).pack(anchor="w", pady=(13, 1))
            self.text(self.page, value).pack(anchor="w")

    def change_store(self):
        source = filedialog.askopenfilename(parent=self.root, filetypes=[("Almacén SQLite", "*.db"), ("Todos", "*.*")])
        if source:
            self.replace_store(Path(source))
            self.done("Almacén abierto")

    def replace_store(self, path):
        with closing(sqlite3.connect(path.resolve(strict=True).as_uri() + "?mode=ro", uri=True)) as candidate:
            candidate.execute("PRAGMA trusted_schema = OFF")
            core.verify_store(candidate)
        next_store = core.open_store(path)
        self.db.close()
        self.db = next_store
        self.path = path


def self_test(report):
    with TemporaryDirectory() as folder:
        root = tk.Tk()
        root.withdraw()
        temp = Path(folder)
        app = Manager(root, temp / "store.db")
        app.checked = lambda action: action()
        try:
            now, password, device = int(time.time()), b"synthetic packager test", "c" * 64
            authority = core.create_authority(app.db, "Prueba", password, now)
            client = core.add_client(app.db, "Cliente de prueba", now)
            core.add_device(app.db, client, device, "Dispositivo de prueba", now)
            cert_id = core.issue(app.db, authority, device, 7, password, now)
            cert, = app.db.execute("SELECT certificate FROM licenses WHERE id=?", (cert_id,)).fetchone()
            key, = app.db.execute("SELECT public_key FROM authorities WHERE id=?", (authority,)).fetchone()
            assert core.verify_certificate(cert, key, device, now)["id"] == cert_id
            snapshot = temp / "backup.db"
            core.backup(app.db, snapshot)
            core.restore(snapshot, temp / "restored.db")
            app.replace_store(temp / "restored.db")
            for page in SECTIONS:
                app.show(page)
                root.update_idletasks()
                assert app.page.winfo_exists()
            report.write_text(json.dumps({"status": "passed", "tk": root.tk.call("info", "patchlevel"),
                                          "panels_rendered": len(SECTIONS), "snapshot_restored": True,
                                          "certificate_verified": True}), encoding="utf-8")
        finally:
            app.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    default = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "CorpMobiCoreLicenseManagerPro" / "authority.db"
    parser.add_argument("--store", type=Path, default=default)
    parser.add_argument("--self-test", type=Path)
    args = parser.parse_args()
    if args.self_test:
        self_test(args.self_test)
        return
    root = tk.Tk()
    try:
        Manager(root, args.store.resolve())
    except EXPECTED_ERRORS as problem:
        root.withdraw()
        messagebox.showerror(TITLE, str(problem), parent=root)
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()
