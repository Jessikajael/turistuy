import customtkinter as ctk
from tkinter import messagebox
from turistuy_backend import Backend


class VentanaCliente(ctk.CTkToplevel):
    def __init__(self, parent, usuario_logueado):
        super().__init__(parent)
        self.backend = Backend()
        self.usuario = usuario_logueado

        self.title(f"Turistuy - Bienvenido {self.usuario}")
        self.geometry("800x600")

        # Traer al frente
        self.attributes("-topmost", True)
        self.after(100, lambda: self.attributes("-topmost", False))
        self.focus_force()

        # Header
        self.header = ctk.CTkFrame(self, height=50, fg_color="#3498DB")
        self.header.pack(fill="x")
        ctk.CTkLabel(self.header, text=f"CLIENTE: {self.usuario.upper()}", font=("Arial", 16, "bold"),
                     text_color="white").pack(side="left", padx=20)
        ctk.CTkButton(self.header, text="🌗", width=40, command=self.cambiar_tema).pack(side="right", padx=10)

        # Tabs
        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(fill="both", expand=True, padx=20, pady=10)

        self.tab_nuevo = self.tabs.add("Nuevo Pedido 📦")
        self.tab_historial = self.tabs.add("Mis Viajes 📋")

        self.interfaz_pedido()
        self.interfaz_historial()

    def cambiar_tema(self):
        if ctk.get_appearance_mode() == "Dark":
            ctk.set_appearance_mode("Light")
        else:
            ctk.set_appearance_mode("Dark")

    # --- PESTAÑA: NUEVO PEDIDO ---
    def interfaz_pedido(self):
        destinos = self.backend.obtener_destinos()

        ctk.CTkLabel(self.tab_nuevo, text="Configura tu viaje", font=("Arial", 20)).pack(pady=10)

        self.seg_tipo = ctk.CTkSegmentedButton(self.tab_nuevo, values=["Terrestre 🚚", "Marítimo 🚢", "Aéreo ✈️"],
                                               command=self.actualizar_precio_vista)
        self.seg_tipo.set("Terrestre 🚚")
        self.seg_tipo.pack(pady=10)

        # Origen y Destino
        self.cb_origen = ctk.CTkComboBox(self.tab_nuevo, values=["Caracas", "Miranda (Tuy)", "Valencia"])
        self.cb_origen.pack(pady=5)

        self.cb_estado = ctk.CTkComboBox(self.tab_nuevo, values=list(destinos.keys()), command=self.actualizar_ciudades)
        self.cb_estado.set("Miranda")
        self.cb_estado.pack(pady=5)

        self.cb_ciudad = ctk.CTkComboBox(self.tab_nuevo, values=destinos["Miranda"])
        self.cb_ciudad.pack(pady=5)

        # Precios
        self.lbl_precio = ctk.CTkLabel(self.tab_nuevo, text="---", font=("Arial", 18, "bold"), text_color="#F39C12")
        self.lbl_precio.pack(pady=20)

        ctk.CTkButton(self.tab_nuevo, text="CONFIRMAR Y PAGAR", fg_color="green", command=self.procesar_pago).pack(
            pady=10)

        self.actualizar_precio_vista(None)  # Carga inicial

    def actualizar_ciudades(self, estado):
        destinos = self.backend.obtener_destinos()
        self.cb_ciudad.configure(values=destinos[estado])
        self.cb_ciudad.set(destinos[estado][0])
        self.actualizar_precio_vista(None)

    def actualizar_precio_vista(self, _):
        usd, bs = self.backend.calcular_precio(self.seg_tipo.get(), self.cb_estado.get())
        self.lbl_precio.configure(text=f"Total: ${usd} USD\n(Bs. {bs:,.2f})")

    def procesar_pago(self):
        usd, bs = self.backend.calcular_precio(self.seg_tipo.get(), self.cb_estado.get())

        # Simulación de pago
        if messagebox.askyesno("Pasarela de Pago", f"¿Desea debitar ${usd} de su cuenta?"):
            self.backend.guardar_pedido(self.usuario, self.seg_tipo.get(), self.cb_origen.get(),
                                        f"{self.cb_estado.get()} - {self.cb_ciudad.get()}", usd, bs)
            messagebox.showinfo("Turistuy", "Pago Aprobado. Viaje en curso.")
            self.refrescar_historial()

    # --- PESTAÑA: HISTORIAL ---
    def interfaz_historial(self):
        self.frame_hist = ctk.CTkScrollableFrame(self.tab_historial, width=700, height=400)
        self.frame_hist.pack(pady=10)
        ctk.CTkButton(self.tab_historial, text="Refrescar Lista", command=self.refrescar_historial).pack()
        self.refrescar_historial()

    def refrescar_historial(self):
        for w in self.frame_hist.winfo_children(): w.destroy()

        viajes = self.backend.obtener_historial_cliente(self.usuario)
        if not viajes:
            ctk.CTkLabel(self.frame_hist, text="No tienes viajes registrados").pack()
            return

        for v in viajes:
            # v = (id, tipo, destino, precio, estatus)
            card = ctk.CTkFrame(self.frame_hist)
            card.pack(fill="x", pady=5)

            txt = f"{v[1]} a {v[2]} | Costo: ${v[3]} | Estado: {v[4]}"
            ctk.CTkLabel(card, text=txt).pack(side="left", padx=10)

            if v[4] != "Finalizado":
                ctk.CTkButton(card, text="Cancelar ❌", width=80, fg_color="red",
                              command=lambda id_p=v[0]: self.accion_cancelar(id_p)).pack(side="right", padx=10)

    def accion_cancelar(self, id_pedido):
        if messagebox.askyesno("Cancelar", "¿Seguro que desea cancelar este viaje?"):
            self.backend.cancelar_pedido(id_pedido)
            self.refrescar_historial()