import sqlite3
import datetime
import re  # Para validar caracteres especiales


class Backend:
    def __init__(self):
        self.db_name = "turistuy_final.db"
        self.tasa_bcv = 64.50  # Tasa Referencial del día
        self.init_db()

    def init_db(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        # Tabla Usuarios (Incluye rol: 'admin' o 'cliente')
        cursor.execute('''CREATE TABLE IF NOT EXISTS usuarios
                          (
                              id
                              INTEGER
                              PRIMARY
                              KEY
                              AUTOINCREMENT,
                              usuario
                              TEXT
                              UNIQUE,
                              password
                              TEXT,
                              rol
                              TEXT
                          )''')

        # Tabla Pedidos (Con precios en USD y BS)
        cursor.execute('''CREATE TABLE IF NOT EXISTS pedidos
                          (
                              id
                              INTEGER
                              PRIMARY
                              KEY
                              AUTOINCREMENT,
                              usuario
                              TEXT,
                              tipo
                              TEXT,
                              origen
                              TEXT,
                              destino
                              TEXT,
                              precio_usd
                              REAL,
                              precio_bs
                              REAL,
                              fecha
                              TEXT,
                              estatus
                              TEXT
                          )''')

        # --- CREAR USUARIO CORPORATIVO PREDEFINIDO ---
        cursor.execute("SELECT * FROM usuarios WHERE usuario = 'wilmergzp123'")
        if not cursor.fetchone():
            cursor.execute("INSERT INTO usuarios (usuario, password, rol) VALUES (?,?,?)",
                           ('wilmergzp123', '12345', 'admin'))

        conn.commit()
        conn.close()

    # --- VALIDACIONES ---
    def validar_registro(self, user, pwd):
        # 1. Longitud mínima
        if len(user) < 5 or len(pwd) < 5:
            return False, "Usuario y contraseña deben tener mínimo 5 caracteres."

        # 2. Caracteres prohibidos (solo letras y números permitidos)
        if not re.match("^[a-zA-Z0-9]+$", user):
            return False, "El usuario no puede tener símbolos (*, comillas, etc)."

        # 3. Verificar si existe
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM usuarios WHERE usuario = ?", (user,))
        existe = cursor.fetchone()
        conn.close()

        if existe:
            return False, "El nombre de usuario ya está en uso."

        return True, "OK"

    def registrar_cliente(self, user, pwd):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO usuarios (usuario, password, rol) VALUES (?,?,?)", (user, pwd, 'cliente'))
        conn.commit()
        conn.close()

    def login(self, user, pwd):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT rol FROM usuarios WHERE usuario = ? AND password = ?", (user, pwd))
        data = cursor.fetchone()
        conn.close()
        return data[0] if data else None

    # --- GEOGRAFÍA Y PRECIOS ---
    def obtener_destinos(self):
        return {
            "Distrito Capital": ["Caracas", "El Paraíso"],
            "Miranda": ["Santa Teresa del Tuy", "Charallave", "Los Teques"],
            "Zulia": ["Maracaibo", "Cabimas"],
            "Carabobo": ["Valencia", "Puerto Cabello"],
            "Nueva Esparta": ["Porlamar", "Pampatar"],
            "Bolívar": ["Puerto Ordaz", "Canaima"]
        }

    def calcular_precio(self, tipo, estado_destino):
        # Precios base realistas
        precios = {"Terrestre 🚚": 30, "Marítimo 🚢": 80, "Aéreo ✈️": 120}
        base = precios.get(tipo, 40)

        # Plus por distancia (simulado)
        plus = 0
        if estado_destino in ["Zulia", "Bolívar", "Nueva Esparta"]:
            plus = 20

        total_usd = base + plus
        total_bs = total_usd * self.tasa_bcv
        return total_usd, total_bs

    # --- GESTIÓN DE PEDIDOS ---
    def guardar_pedido(self, user, tipo, origen, destino, usd, bs):
        fecha = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO pedidos (usuario, tipo, origen, destino, precio_usd, precio_bs, fecha, estatus) VALUES (?,?,?,?,?,?,?,?)",
            (user, tipo, origen, destino, usd, bs, fecha, "En Proceso ⏳"))
        conn.commit()
        conn.close()

    def obtener_historial_cliente(self, user):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT id, tipo, destino, precio_usd, estatus FROM pedidos WHERE usuario = ?", (user,))
        return cursor.fetchall()

    def cancelar_pedido(self, id_pedido):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM pedidos WHERE id = ?", (id_pedido,))
        conn.commit()
        conn.close()

    def obtener_todo_corporativo(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM pedidos")  # Trae todo para el admin
        return cursor.fetchall()

    def eliminar_usuario(self, user_to_delete):
        if user_to_delete == "wilmergzp123": return False  # Protección al admin
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM usuarios WHERE usuario = ?", (user_to_delete,))
        conn.commit()
        conn.close()
        return True