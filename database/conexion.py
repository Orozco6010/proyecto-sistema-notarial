import sqlite3
import hashlib  # <--- ASEGÚRATE DE QUE ESTA LÍNEA ESTÉ AQUÍ

def generar_hash(password):
    """Genera un hash seguro utilizando el algoritmo SHA-256."""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def conectar_db():
    conexion = sqlite3.connect("database/notaria.db")
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion

# Inicialización estructural de las tablas
conexion = conectar_db()
cursor = conexion.cursor()

# (Aquí abajo continúa todo tu código normal de las tablas nacimientos, matrimonios, etc.)
# ...

# ====================================================================
# CONFIGURACIÓN DE TUS CREDENCIALES OFICIALES (ADMINISTRADOR)
# ====================================================================
usuario_admin = "JuanOrozcoNot02"
clave_admin = "Maximiliano2705." 
hash_seguro = generar_hash(clave_admin)

# Validamos si ya existe el administrador para no duplicarlo
cursor.execute("SELECT id FROM usuarios WHERE usuario = ?", (usuario_admin,))
if not cursor.fetchone():
    cursor.execute("""
    INSERT INTO usuarios (usuario, password_hash, nombre_completo) 
    VALUES (?, ?, ?)
    """, (usuario_admin, hash_seguro, "Juan Orozco - Notario 02"))

conexion.commit()
conexion.close()