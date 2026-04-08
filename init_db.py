from database import get_connection
from auth import hash_password

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        categoria TEXT,
        stock INTEGER NOT NULL,
        precio_compra REAL NOT NULL,
        precio_venta REAL NOT NULL,
        activo INTEGER NOT NULL DEFAULT 1
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        telefono TEXT,
        activo INTEGER NOT NULL DEFAULT 1
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS ventas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER,
        producto_id INTEGER NOT NULL,
        cantidad INTEGER NOT NULL,
        precio_unitario REAL NOT NULL,
        costo_unitario REAL NOT NULL,
        total REAL NOT NULL,
        costo_total REAL NOT NULL,
        ganancia REAL NOT NULL,
        abonado REAL NOT NULL DEFAULT 0,
        saldo REAL NOT NULL DEFAULT 0,
        fecha TEXT NOT NULL,
        FOREIGN KEY (cliente_id) REFERENCES clientes(id),
        FOREIGN KEY (producto_id) REFERENCES productos(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS movimientos_stock (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        producto_id INTEGER NOT NULL,
        tipo TEXT NOT NULL,
        cantidad INTEGER NOT NULL,
        fecha TEXT NOT NULL,
        FOREIGN KEY (producto_id) REFERENCES productos(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS abonos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        venta_id INTEGER NOT NULL,
        monto REAL NOT NULL,
        fecha TEXT NOT NULL,
        FOREIGN KEY (venta_id) REFERENCES ventas(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        usuario TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        rol TEXT NOT NULL,
        activo INTEGER NOT NULL DEFAULT 1
    )
    """)

    # ===== MIGRACIÓN CLIENTES.ACTIVO SI LA TABLA YA EXISTÍA =====
    columnas_clientes = [row[1] for row in cur.execute("PRAGMA table_info(clientes)").fetchall()]
    if "activo" not in columnas_clientes:
        cur.execute("ALTER TABLE clientes ADD COLUMN activo INTEGER NOT NULL DEFAULT 1")

    # Crear admin por defecto si no existe ningún usuario
    existe_usuario = cur.execute("""
        SELECT COUNT(*) AS total
        FROM usuarios
    """).fetchone()[0]

    if existe_usuario == 0:
        cur.execute("""
            INSERT INTO usuarios (nombre, usuario, password_hash, rol, activo)
            VALUES (?, ?, ?, ?, ?)
        """, (
            "ADMINISTRADOR",
            "ADMIN",
            hash_password("Admin1234"),
            "ADMIN",
            1
        ))

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()