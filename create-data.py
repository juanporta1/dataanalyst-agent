import sqlite3
import random
from datetime import datetime, timedelta

# Nombre del archivo de base de datos
DB_NAME = "ecommerce.db"


def crear_base_datos():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    print(f"🔧 Creando base de datos: {DB_NAME}...")

    # 1. Limpiar tablas viejas si existen
    cursor.execute("DROP TABLE IF EXISTS ventas")
    cursor.execute("DROP TABLE IF EXISTS productos")

    # 2. Crear tabla de Productos
    cursor.execute(
        """
    CREATE TABLE productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        categoria TEXT NOT NULL,
        precio REAL NOT NULL
    )
    """
    )

    # 3. Crear tabla de Ventas
    cursor.execute(
        """
    CREATE TABLE ventas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        producto_id INTEGER,
        cantidad INTEGER,
        total REAL,
        fecha TEXT, -- SQLite usa TEXT para fechas (ISO 8601)
        FOREIGN KEY(producto_id) REFERENCES productos(id)
    )
    """
    )

    # 4. Datos semilla: Productos
    lista_productos = [
        ("Laptop Pro", "Electrónica", 1200.00),
        ("Auriculares Noise", "Electrónica", 250.50),
        ("Monitor 4K", "Electrónica", 400.00),
        ("Silla Ergonómica", "Muebles", 150.00),
        ("Escritorio", "Muebles", 200.00),
        ("Cafetera Auto", "Hogar", 85.00),
        ("Robot Aspirador", "Hogar", 300.00),
        ("Camiseta Dev", "Ropa", 25.00),
        ("Zapatillas Run", "Ropa", 80.00),
    ]

    cursor.executemany(
        "INSERT INTO productos (nombre, categoria, precio) VALUES (?, ?, ?)",
        lista_productos,
    )
    print(f"✅ Insertados {len(lista_productos)} productos.")

    # 5. Generar Ventas (Simulando últimos 3 meses)
    ventas = []
    fecha_hoy = datetime.now()

    # Generamos 200 ventas aleatorias
    for _ in range(200):
        # Elegir un producto al azar (indices 1 a 9)
        prod_idx = random.randint(0, len(lista_productos) - 1)
        producto = lista_productos[prod_idx]

        prod_id = prod_idx + 1  # SQLite IDs empiezan en 1
        precio_unitario = producto[2]

        # Cantidad aleatoria entre 1 y 5
        cantidad = random.randint(1, 5)
        total = round(precio_unitario * cantidad, 2)

        # Fecha aleatoria en los últimos 90 días
        dias_atras = random.randint(0, 90)
        fecha_venta = (fecha_hoy - timedelta(days=dias_atras)).strftime("%Y-%m-%d")

        ventas.append((prod_id, cantidad, total, fecha_venta))

    cursor.executemany(
        "INSERT INTO ventas (producto_id, cantidad, total, fecha) VALUES (?, ?, ?, ?)",
        ventas,
    )
    print(f"✅ Insertadas {len(ventas)} ventas simuladas.")

    conn.commit()
    conn.close()
    print("🚀 ¡Base de datos lista!")


if __name__ == "__main__":
    crear_base_datos()
