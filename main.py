import customtkinter as ctk
from tkinter import messagebox
from turistuy_backend import Backend
from panel_admin import VentanaAdmin
from panel_cliente import VentanaCliente

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")


class AppLogin(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.backend = Backend()
        self.title("Turistuy - Inicio de Sesión")
        self.geometry("400x550")

        # Logo o Título Principal
        ctk.CTkLabel(self, text="🚢 TURISTUY ✈️", font=("Arial", 30, "bold"), text_color="#3498DB").pack(pady=40)

        # Frame de Login
        self.frame = ctk.CTkFrame(self)
        self.frame.pack(pady=20, padx=40, fill="both", expand=True)

        ctk.CTkLabel(self.frame, text="Usuario").pack(pady=(20, 5))
        self.ent_user = ctk.CTkEntry(self.frame, placeholder_text="Ingrese usuario")
        self.ent_user.pack(pady=5)

        ctk.CTkLabel(self.frame, text="Contraseña").pack(pady=5)
        self.ent_pass = ctk.CTkEntry(self.frame, show="*", placeholder_text="Ingrese contraseña")
        self.ent_pass.pack(pady=5)

        # Botón Iniciar Sesión
        ctk.CTkButton(self.frame, text="INICIAR SESIÓN", height=40, command=self.verificar_login).pack(pady=20)

        # Separador
        ctk.CTkLabel(self.frame, text="¿No tienes cuenta?").pack(pady=(10, 0))

        # Botón Crear Cuenta (Abre otra ventana)
        ctk.CTkButton(self.frame, text="Crear Cuenta Cliente", fg_color="transparent", border_width=2,
                      text_color=("gray10", "#DCE4EE"), command=self.abrir_registro).pack(pady=10)

    def verificar_login(self):
        u = self.ent_user.get()
        p = self.ent_pass.get()

        rol = self.backend.login(u, p)

        if rol == 'admin':
            self.withdraw()  # Ocultar login
            VentanaAdmin(self)  # Abrir Admin
        elif rol == 'cliente':
            self.withdraw()  # Ocultar login
            VentanaCliente(self, u)  # Abrir Cliente y pasarle el nombre
        else:
            messagebox.showerror("Error", "Datos incorrectos")

    def abrir_registro(self):
        VentanaRegistro(self)


# --- VENTANA DE REGISTRO (Separada) ---
class VentanaRegistro(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.backend = Backend()
        self.title("Crear Nueva Cuenta")
        self.geometry("400x400")

        # Prioridad de ventana
        self.attributes("-topmost", True)
        self.after(100, lambda: self.attributes("-topmost", False))
        self.focus_force()

        ctk.CTkLabel(self, text="Registro de Cliente", font=("Arial", 20, "bold")).pack(pady=20)

        self.ent_new_user = ctk.CTkEntry(self, placeholder_text="Usuario (Mín 5 letras)")
        self.ent_new_user.pack(pady=10)

        self.ent_new_pass = ctk.CTkEntry(self, placeholder_text="Contraseña (Mín 5 letras)")
        self.ent_new_pass.pack(pady=10)

        ctk.CTkLabel(self, text="* No usar caracteres especiales", text_color="gray").pack()

        ctk.CTkButton(self, text="REGISTRARSE", fg_color="green", command=self.crear_cuenta).pack(pady=20)

    def crear_cuenta(self):
        u = self.ent_new_user.get()
        p = self.ent_new_pass.get()

        valido, mensaje = self.backend.validar_registro(u, p)

        if valido:
            self.backend.registrar_cliente(u, p)
            messagebox.showinfo("Éxito", "Cuenta creada. Por favor inicie sesión.")
            self.destroy()
        else:
            messagebox.showwarning("Atención", mensaje)


if __name__ == "__main__":
    app = AppLogin()
    app.mainloop()