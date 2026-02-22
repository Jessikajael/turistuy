import customtkinter as ctk
from tkinter import messagebox
from turistuy_backend import Backend


class VentanaAdmin(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.backend = Backend()

        # Configuración de Ventana
        self.title("Turistuy - ACCESO CORPORATIVO")
        self.geometry("900x600")

        # Truco para que la ventana aparezca AL FRENTE siempre
        self.attributes("-topmost", True)
        self.after(100, lambda: self.attributes("-topmost", False))
        self.focus_force()

        # Header
        self.header = ctk.CTkFrame(self, height=50, fg_color="#2C3E50")
        self.header.pack(fill="x")
        ctk.CTkLabel(self.header, text="ADMINISTRACIÓN - WILMERGZP123", font=("Arial", 20, "bold")).pack(side="left",
                                                                                                         padx=20,
                                                                                                         pady=10)

        # Botón Tema
        ctk.CTkButton(self.header, text="💡 Tema", width=60, command=self.cambiar_tema).pack(side="right", padx=10)

        # Tabs
        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(fill="both", expand=True, padx=20, pady=20)

        self.tab_monitor = self.tabs.add("Monitor de Viajes")
        self.tab_usuarios = self.tabs.add("Gestión de Usuarios")

        self.construir_monitor()
        self.construir_usuarios()

    def cambiar_tema(self):
        if ctk.get_appearance_mode() == "Dark":
            ctk.set_appearance_mode("Light")
        else:
            ctk.set_appearance_mode("Dark")

    def construir_monitor(self):
        # Botón actualizar
        ctk.CTkButton(self.tab_monitor, text="🔄 Actualizar Datos", command=self.actualizar_monitor).pack(pady=10)

        self.scroll_viajes = ctk.CTkScrollableFrame(self.tab_monitor, width=800, height=400)
        self.scroll_viajes.pack()
        self.actualizar_monitor()

    def actualizar_monitor(self):
        for w in self.scroll_viajes.winfo_children(): w.destroy()

        datos = self.backend.obtener_todo_corporativo()
        for d in datos:
            # d = (id, usuario, tipo, origen, destino, usd, bs, fecha, estatus)
            f = ctk.CTkFrame(self.scroll_viajes)
            f.pack(fill="x", pady=5)

            info = f"ID:{d[0]} | Cliente: {d[1]} | {d[2]} -> {d[4]} | 📅 {d[7]}"
            ctk.CTkLabel(f, text=info, font=("Consolas", 12)).pack(side="left", padx=10)
            ctk.CTkLabel(f, text=f"${d[5]}", text_color="green").pack(side="right", padx=10)

    def construir_usuarios(self):
        ctk.CTkLabel(self.tab_usuarios, text="Eliminar Usuario del Sistema", text_color="red").pack(pady=20)
        self.entry_del_user = ctk.CTkEntry(self.tab_usuarios, placeholder_text="Nombre de usuario")
        self.entry_del_user.pack(pady=10)

        ctk.CTkButton(self.tab_usuarios, text="ELIMINAR CUENTA", fg_color="red", command=self.borrar_usuario).pack(
            pady=10)

    def borrar_usuario(self):
        u = self.entry_del_user.get()
        if self.backend.eliminar_usuario(u):
            messagebox.showinfo("Admin", f"Usuario {u} eliminado.")
        else:
            messagebox.showerror("Error", "No se puede eliminar (Puede ser admin o no existe).")