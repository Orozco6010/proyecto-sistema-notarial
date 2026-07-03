from tkinter import *
from tkinter import ttk
from tkinter import messagebox

# Asegúrate de que extraiga ambas funciones de tu base de datos
from database.conexion import conectar_db, generar_hash

# =====================================================
# ESTADO GLOBAL DE CONTROL DE ACCESO (RBAC)
# =====================================================
sesion_admin = False  # False = Modo Consulta Estricta (Solo botón de búsqueda)

# =====================================================
# CONFIGURACIÓN VENTANA PRINCIPAL
# =====================================================
ventana = Tk()
ventana.title("SISTEMA NOTARIAL - NOTARÍA 02 DE MEDELLÍN")
ventana.geometry("1180x700")
ventana.config(bg="#1a1a2e")
ventana.resizable(False, False)

# =====================================================
# ESTILOS GRÁFICOS (TTK)
# =====================================================
style = ttk.Style()
style.theme_use("default")
style.configure("Treeview", background="white", foreground="black", rowheight=28, font=("Segoe UI", 10))
style.configure("Treeview.Heading", background="#0f3460", foreground="white", font=("Segoe UI", 10, "bold"))

# =====================================================
# CAPAS Y MARCOS ESTRUCTURALES
# =====================================================
topbar = Frame(ventana, bg="#0f3460", height=55)
topbar.pack(fill=X)

Label(topbar, text="⚖ SISTEMA NOTARIAL - NOTARÍA 02 MEDELLÍN", bg="#0f3460", fg="white", font=("Segoe UI", 16, "bold")).pack(side=LEFT, padx=20, pady=10)

contenedor = Frame(ventana, bg="#1a1a2e")
contenedor.pack(fill=BOTH, expand=True)

sidebar = Frame(contenedor, bg="#16213e", width=220)
sidebar.pack(side=LEFT, fill=Y)

area = Frame(contenedor, bg="#f2f2f2")
area.pack(side=LEFT, fill=BOTH, expand=True)

BTN = {"font": ("Segoe UI", 11, "bold"), "relief": FLAT, "cursor": "hand2", "padx": 20, "pady": 10}
modulo_actual = None 

# =====================================================
# CONTROLADOR DE AUTENTICACIÓN
# =====================================================
def abrir_login():
    global sesion_admin
    if sesion_admin:
        sesion_admin = False
        lbl_estado.config(text="Modo: Consulta Pública", fg="#f39c12")
        btn_login_top.config(text="🔐 INICIAR SESIÓN", bg="#27ae60")
        messagebox.showinfo("Seguridad", "Sesión cerrada. Regresando a Modo Consulta Pública.")
        if modulo_actual: modulo_actual()
        return

    ventana_login = Toplevel(ventana)
    ventana_login.title("AUTENTICACIÓN RESTRINGIDA")
    ventana_login.geometry("400x300")
    ventana_login.config(bg="#1a1a2e")
    ventana_login.resizable(False, False)
    ventana_login.transient(ventana)
    ventana_login.grab_set()

    Label(ventana_login, text="SISTEMA INTERNO N02", font=("Segoe UI", 14, "bold"), bg="#1a1a2e", fg="white").pack(pady=20)

    frame_campos = Frame(ventana_login, bg="#1a1a2e")
    frame_campos.pack(fill=X, padx=40)

    Label(frame_campos, text="Usuario:", bg="#1a1a2e", fg="white").pack(anchor=W)
    ent_usuario = Entry(frame_campos, font=("Segoe UI", 11), relief=SOLID)
    ent_usuario.pack(fill=X, ipady=4, pady=5)

    Label(frame_campos, text="Contraseña:", bg="#1a1a2e", fg="white").pack(anchor=W)
    ent_pass = Entry(frame_campos, font=("Segoe UI", 11), show="*", relief=SOLID)
    ent_pass.pack(fill=X, ipady=4, pady=5)

    def ejecutar_login():
        global sesion_admin
        u = ent_usuario.get()
        p = ent_pass.get()
        
        # Ciframos lo que escribes en la pantalla para compararlo con la DB
        hash_ingresado = generar_hash(p)

        con = conectar_db()
        cur = con.cursor()
        cur.execute("SELECT nombre_completo FROM usuarios WHERE usuario = ? AND password_hash = ?", (u, hash_ingresado))
        resultado = cur.fetchone()
        con.close()

        if resultado:
            sesion_admin = True
            lbl_estado.config(text=f"Admin: {resultado[0]}", fg="#2ecc71")
            btn_login_top.config(text="🔓 CERRAR SESIÓN", bg="#c0392b")
            messagebox.showinfo("Éxito", "Acceso total concedido a la Notaría 02 de Medellín.")
            ventana_login.destroy()
            if modulo_actual: modulo_actual() # Redibuja el formulario de inmediato
        else:
            messagebox.showerror("Error", "Credenciales incorrectas. Acceso Denegado.")

    Button(ventana_login, text="INGRESAR", bg="#e74c3c", fg="white", font=("Segoe UI", 11, "bold"), command=ejecutar_login, relief=FLAT, cursor="hand2").pack(fill=X, padx=40, pady=20)

lbl_estado = Label(topbar, text="Modo: Consulta Pública", bg="#0f3460", fg="#f39c12", font=("Segoe UI", 11, "bold"))
lbl_estado.pack(side=RIGHT, padx=15)

btn_login_top = Button(topbar, text="🔐 INICIAR SESIÓN", bg="#27ae60", fg="white", font=("Segoe UI", 10, "bold"), relief=FLAT, command=abrir_login, cursor="hand2")
btn_login_top.pack(side=RIGHT, padx=10, pady=10)

# =====================================================
# COMPONENTES AUXILIARES DE FORMULARIOS Y BÚSQUEDA
# =====================================================
# =====================================================
# ETIQUETAS PERSONALIZADAS DE LOS FORMULARIOS
# =====================================================
ETIQUETAS = {
    "serial": "Serial",
    "nombres": "Nombres",
    "apellidos": "Apellidos",
    "fecha_nacimiento": "Fecha de nacimiento",
    "sexo": "Sexo",
    "padre": "Padre",
    "madre": "Madre",
    "fecha_defuncion": "Fecha de defunción",
    "tomo": "Tomo",
    "folio": "Folio",

    "nombres_el": "Nombre del contrayente",
    "apellidos_el": "Apellidos del contrayente",

    "nombres_ella": "Nombre de la contrayente",
    "apellidos_ella": "Apellidos de la contrayente",

    "fecha_matrimonio": "Fecha del matrimonio",
    "lugar": "Lugar del matrimonio"
}

def crear_campo(parent, campo):
    frame = Frame(parent, bg="#f2f2f2")
    frame.pack(fill=X, pady=4)
    
    # =====================================================
# VALIDADOR DE SERIAL DUPLICADO
# =====================================================
# =====================================================
# VALIDADOR DE SERIAL DUPLICADO
# =====================================================
# ✅ Esta función debe estar en el nivel RAÍZ del archivo,
#    ANTES de crear_campo y ANTES de manejar_nacimientos

def serial_existe(tabla, serial, id_actual=None):
    con = conectar_db()
    cur = con.cursor()
    if id_actual:
        cur.execute(
            f"SELECT id FROM {tabla} WHERE serial = ? AND id <> ?",
            (serial, id_actual)
        )
    else:
        cur.execute(
            f"SELECT id FROM {tabla} WHERE serial = ?",
            (serial,)
        )
    existe = cur.fetchone() is not None
    con.close()
    return existe


def crear_campo(parent, campo):
    # ✅ Sin nada de serial_existe aquí adentro
    frame = Frame(parent, bg="#f2f2f2")
    frame.pack(fill=X, pady=4)

    Label(
        frame,
        text=ETIQUETAS.get(campo, campo),
        bg="#f2f2f2",
        font=("Segoe UI", 10, "bold")
    ).pack(anchor=W)

    entrada = Entry(frame, font=("Segoe UI", 11), relief=SOLID, bd=1)
    entrada.pack(fill=X, ipady=4)
    return entrada

def abrir_busqueda(tabla_db, callback):
    ventana_busqueda = Toplevel(ventana)
    ventana_busqueda.title("BÚSQUEDA REGISTRAL")
    ventana_busqueda.geometry("900x500")
    ventana_busqueda.config(bg="white")
    ventana_busqueda.transient(ventana)

    Label(ventana_busqueda, text=f"CONSULTA REGISTRAL DE {tabla_db.upper()}", font=("Segoe UI", 14, "bold"), bg="white", fg="#0f3460").pack(pady=10)

    txt_buscar = Entry(ventana_busqueda, font=("Segoe UI", 12), relief=SOLID, bd=1)
    txt_buscar.pack(fill=X, padx=20, ipady=5)

    frame_tabla = Frame(ventana_busqueda)
    frame_tabla.pack(fill=BOTH, expand=True, padx=20, pady=20)

    tabla = ttk.Treeview(frame_tabla, columns=("ID", "SERIAL", "NOMBRE", "APELLIDO"), show="headings")
    for col in ("ID", "SERIAL", "NOMBRE", "APELLIDO"):
        tabla.heading(col, text=col)
    tabla.pack(fill=BOTH, expand=True)

    def cargar(event=None):
        for item in tabla.get_children(): tabla.delete(item)
        texto = txt_buscar.get()
        con = conectar_db()
        cur = con.cursor()
        
        if tabla_db == "matrimonios":
            cur.execute(f"SELECT id, serial, nombres_el, apellidos_el FROM matrimonios WHERE nombres_el LIKE ? OR apellidos_el LIKE ?", (f"%{texto}%", f"%{texto}%"))
        else:
            cur.execute(f"SELECT id, serial, nombres, apellidos FROM {tabla_db} WHERE nombres LIKE ? OR apellidos LIKE ?", (f"%{texto}%", f"%{texto}%"))
            
        for fila in cur.fetchall(): tabla.insert("", END, values=fila)
        con.close()

    txt_buscar.bind("<KeyRelease>", cargar)

    def seleccionar(event):
        if not sesion_admin:
            messagebox.showwarning("Modo Consulta", "Permisos insuficientes para editar este registro.")
            return
        item = tabla.selection()
        if not item: return
        datos = tabla.item(item)["values"]
        callback(datos[0])
        ventana_busqueda.destroy()

    tabla.bind("<Double-1>", seleccionar)
    cargar()

# =====================================================
# RENDERIZADO DINÁMICO DE MÓDULOS (NAC / MAT / DEF)
# =====================================================
def generar_vista_modulo(titulo_modulo, tabla_db, campos_lista, funcion_guardar=None, funcion_actualizar=None, funcion_eliminar=None, funcion_cargar=None, var_id=None):
    """Genera la interfaz de forma completamente dinámica respetando el estado del Administrador"""
    for widget in area.winfo_children(): 
        widget.destroy()

    Label(area, text=titulo_modulo, bg="#f2f2f2", fg="#0f3460", font=("Segoe UI", 18, "bold")).pack(pady=20)

    # Si es Administrador: Dibujar todo el Formulario de entrada de datos
    entradas = {}
    if sesion_admin:
        form = Frame(area, bg="#f2f2f2")
        form.pack(fill=X, padx=40, pady=10)
        
        col1 = Frame(form, bg="#f2f2f2")
        col1.pack(side=LEFT, fill=BOTH, expand=True, padx=10)
        col2 = Frame(form, bg="#f2f2f2")
        col2.pack(side=LEFT, fill=BOTH, expand=True, padx=10)

        mitad = len(campos_lista) // 2 + len(campos_lista) % 2
        for i, campo in enumerate(campos_lista):
            target_col = col1 if i < mitad else col2
            entradas[campo] = crear_campo(target_col, campo)
    else:
        # Si es usuario general: Mostrar un espacio decorativo limpio
        frame_decorativo = Frame(area, bg="#f2f2f2")
        frame_decorativo.pack(pady=40)
        Label(frame_decorativo, text="Bienvenido al módulo de consultas públicas.\nPulse el botón inferior para realizar una búsqueda en los archivos.", 
            bg="#f2f2f2", fg="#555555", font=("Segoe UI", 12, "italic")).pack()

    # Contenedor de Botones
    frame_btn = Frame(area, bg="#f2f2f2")
    frame_btn.pack(pady=30)

    # ÚNICO CONTROL PARA USUARIO GENERAL: El botón de búsqueda
    Button(frame_btn, text="🔍 BUSCAR REGISTROS", bg="#2980b9", fg="white", 
           command=lambda: abrir_busqueda(tabla_db, lambda id_reg: funcion_cargar(id_reg, entradas) if funcion_cargar else None), **BTN).pack(side=LEFT, padx=10)

    # Si es Administrador: Inyectar las funciones extendidas sobre la UI
    if sesion_admin:
        Button(frame_btn, text="💾 GUARDAR", bg="#27ae60", fg="white", command=lambda: funcion_guardar(entradas), **BTN).pack(side=LEFT, padx=5)
        Button(frame_btn, text="✏ ACTUALIZAR", bg="#1abc9c", fg="white", command=lambda: funcion_actualizar(entradas), **BTN).pack(side=LEFT, padx=5)
        Button(frame_btn, text="🗑 ELIMINAR", bg="#c0392b", fg="white", command=funcion_eliminar, **BTN).pack(side=LEFT, padx=5)

# =====================================================
# LOGICA DE CONTROL DE DATOS POR COMPONENTE
# =====================================================
id_actual = StringVar()

def manejar_nacimientos():
    global modulo_actual
    modulo_actual = manejar_nacimientos
    campos = ["serial", "nombres", "apellidos", "fecha_nacimiento", "sexo", "padre", "madre", "tomo", "folio"]

    def guardar(entries):
        serial = entries["serial"].get().strip()

        # ✅ Indentado DENTRO de guardar
        if serial_existe("nacimientos", serial):
            messagebox.showwarning(
                "Serial duplicado",
                f"Ya existe un registro de nacimiento con el serial:\n\n{serial}"
            )
            return

        con = conectar_db()
        cur = con.cursor()
        cur.execute(
            "INSERT INTO nacimientos(serial, nombres, apellidos, fecha_nacimiento, sexo, padre, madre, tomo, folio) VALUES(?,?,?,?,?,?,?,?,?)",
            (
                entries["serial"].get(), 
                entries["nombres"].get(), 
                entries["apellidos"].get(),
                entries["fecha_nacimiento"].get(), 
                entries["sexo"].get(), 
                entries["padre"].get(),
                entries["madre"].get(), 
                entries["tomo"].get(), 
                entries["folio"].get()
            )
        )
        con.commit()
        con.close()
        messagebox.showinfo("Éxito", "Registro de Nacimiento guardado.")
        manejar_nacimientos()

    def cargar(id_reg, entries):
        con = conectar_db()
        cur = con.cursor()
        cur.execute("SELECT * FROM nacimientos WHERE id=?", (id_reg,))
        reg = cur.fetchone()
        con.close()
        id_actual.set(reg[0])
        for i, campo in enumerate(campos, start=1):
            entries[campo].delete(0, END)
            entries[campo].insert(0, reg[i] if reg[i] else "")

    def actualizar(entries):
        # ✅ Primero verificar que hay registro activo
        if not id_actual.get():
            messagebox.showwarning("Advertencia", "No hay ningún registro seleccionado.")
            return

        serial = entries["serial"].get().strip()

        # ✅ Luego verificar duplicado excluyendo el registro actual
        if serial_existe("nacimientos", serial, id_actual.get()):
            messagebox.showwarning(
                "Serial duplicado",
                f"Ya existe otro registro con el serial:\n\n{serial}"
            )
            return

        con = conectar_db()
        cur = con.cursor()
        cur.execute(
            "UPDATE nacimientos SET serial=?, nombres=?, apellidos=?, fecha_nacimiento=?, sexo=?, padre=?, madre=?, tomo=?, folio=? WHERE id=?",
            (
                entries["serial"].get(), 
                entries["nombres"].get(), 
                entries["apellidos"].get(),
                entries["fecha_nacimiento"].get(), 
                entries["sexo"].get(), 
                entries["padre"].get(),
                entries["madre"].get(), 
                entries["tomo"].get(), 
                entries["folio"].get(), 
                id_actual.get()
            )
        )
        con.commit()
        con.close()
        messagebox.showinfo("Éxito", "Registro de Nacimiento actualizado.")

    def eliminar():
        if not id_actual.get(): return
        if messagebox.askyesno("Confirmar", "¿Eliminar este registro permanentemente?"):
            con = conectar_db()
            cur = con.cursor()
            cur.execute("DELETE FROM nacimientos WHERE id=?", (id_actual.get(),))
        # Resetear el autoincremento al máximo ID actual
            cur.execute("UPDATE sqlite_sequence SET seq = (SELECT COALESCE(MAX(id), 0) FROM nacimientos) WHERE name = 'nacimientos'")
            con.commit()
            con.close()
            messagebox.showinfo("Eliminado", "Registro removido.")
            manejar_nacimientos()

    generar_vista_modulo("MÓDULO DE NACIMIENTOS", "nacimientos", campos, guardar, actualizar, eliminar, cargar)

def manejar_matrimonios():
    global modulo_actual
    modulo_actual = manejar_matrimonios
    campos = ["serial", "nombres_el", "apellidos_el", "nombres_ella", "apellidos_ella", "fecha_matrimonio", "lugar", "tomo", "folio"]

    def guardar(entries):
        serial = entries["serial"].get().strip()

        if serial_existe("matrimonios", serial):
            messagebox.showwarning(
                "Serial duplicado",
                f"Ya existe un registro de matrimonio con el serial:\n\n{serial}"
            )
            return

        con = conectar_db()
        cur = con.cursor()
        cur.execute(
            "INSERT INTO matrimonios(serial, nombres_el, apellidos_el, nombres_ella, apellidos_ella, fecha_matrimonio, lugar, tomo, folio) VALUES(?,?,?,?,?,?,?,?,?)",
            (
                entries["serial"].get(),
                entries["nombres_el"].get(),
                entries["apellidos_el"].get(),
                entries["nombres_ella"].get(),
                entries["apellidos_ella"].get(),
                entries["fecha_matrimonio"].get(), 
                entries["lugar"].get(),
                entries["tomo"].get(), 
                entries["folio"].get()
            )
        )
        con.commit()
        con.close()
        messagebox.showinfo("Éxito", "Registro de Matrimonio guardado.")
        manejar_matrimonios()

    def actualizar(entries):
        if not id_actual.get():
            messagebox.showwarning("Advertencia", "No hay ningún registro seleccionado.")
            return

        serial = entries["serial"].get().strip()

        if serial_existe("matrimonios", serial, id_actual.get()):
            messagebox.showwarning(
                "Serial duplicado",
                f"Ya existe otro registro de matrimonio con el serial:\n\n{serial}"
            )
            return

        con = conectar_db()
        cur = con.cursor()
        cur.execute(
            "UPDATE matrimonios SET serial=?, nombres_el=?, apellidos_el=?, nombres_ella=?, apellidos_ella=?, fecha_matrimonio=?, lugar=?, tomo=?, folio=? WHERE id=?",
            (
                entries["serial"].get(),
                entries["nombres_el"].get(),
                entries["apellidos_el"].get(),
                entries["nombres_ella"].get(),
                entries["apellidos_ella"].get(),
                entries["fecha_matrimonio"].get(),
                entries["lugar"].get(),
                entries["tomo"].get(),
                entries["folio"].get(),
                id_actual.get()
            )
        )
        con.commit()
        con.close()
        messagebox.showinfo("Éxito", "Registro de Matrimonio actualizado.")

    def eliminar():
        if not id_actual.get(): return
        if messagebox.askyesno("Confirmar", "¿Eliminar registro?"):
            con = conectar_db()
            cur = con.cursor()
            cur.execute("DELETE FROM matrimonios WHERE id=?", (id_actual.get(),))
            cur.execute("UPDATE sqlite_sequence SET seq = (SELECT COALESCE(MAX(id), 0) FROM matrimonios) WHERE name = 'matrimonios'")
            con.commit()
            con.close()
            manejar_matrimonios()
            
    def cargar(id_reg, entries):
        con = conectar_db()
        cur = con.cursor()
        cur.execute("SELECT * FROM matrimonios WHERE id=?", (id_reg,))
        reg = cur.fetchone()
        con.close()
        id_actual.set(reg[0])
        for i, campo in enumerate(campos, start=1):
            entries[campo].delete(0, END)
            entries[campo].insert(0, reg[i] if reg[i] else "")

    generar_vista_modulo("MÓDULO DE MATRIMONIOS", "matrimonios", campos, guardar, actualizar, eliminar, cargar)

def manejar_defunciones():
    global modulo_actual
    modulo_actual = manejar_defunciones
    campos = ["serial", "nombres", "apellidos", "fecha_defuncion", "tomo", "folio"]

    def guardar(entries):
        serial = entries["serial"].get().strip()

        if serial_existe("defunciones", serial):
            messagebox.showwarning(
                "Serial duplicado",
                f"Ya existe un registro de defunción con el serial:\n\n{serial}"
            )
            return

        con = conectar_db()
        cur = con.cursor()
        cur.execute(
            "INSERT INTO defunciones(serial, nombres, apellidos, fecha_defuncion, tomo, folio) VALUES(?,?,?,?,?,?)",
            (
                entries["serial"].get(),
                entries["nombres"].get(),
                entries["apellidos"].get(),
                entries["fecha_defuncion"].get(),
                entries["tomo"].get(),
                entries["folio"].get()
            )
        )
        con.commit()
        con.close()
        messagebox.showinfo("Éxito", "Registro de Defunción guardado.")
        manejar_defunciones()

    def actualizar(entries):
        if not id_actual.get():
            messagebox.showwarning("Advertencia", "No hay ningún registro seleccionado.")
            return

        serial = entries["serial"].get().strip()

        if serial_existe("defunciones", serial, id_actual.get()):
            messagebox.showwarning(
                "Serial duplicado",
                f"Ya existe otro registro de defunción con el serial:\n\n{serial}"
            )
            return

        con = conectar_db()
        cur = con.cursor()
        cur.execute(
            "UPDATE defunciones SET serial=?, nombres=?, apellidos=?, fecha_defuncion=?, tomo=?, folio=? WHERE id=?",
            (
                entries["serial"].get(),
                entries["nombres"].get(),
                entries["apellidos"].get(),
                entries["fecha_defuncion"].get(),
                entries["tomo"].get(),
                entries["folio"].get(),
                id_actual.get()
            )
        )
        con.commit()
        con.close()
        messagebox.showinfo("Éxito", "Registro de Defunción actualizado.")

    def eliminar():
        if not id_actual.get(): return
        if messagebox.askyesno("Confirmar", "¿Eliminar?"):
            con = conectar_db()
            cur = con.cursor()
            cur.execute("DELETE FROM defunciones WHERE id=?", (id_actual.get(),))
            cur.execute("UPDATE sqlite_sequence SET seq = (SELECT COALESCE(MAX(id), 0) FROM defunciones) WHERE name = 'defunciones'")
            con.commit()
            con.close()
            manejar_defunciones()
            
    def cargar(id_reg, entries):
            con = conectar_db()
            cur = con.cursor()
            cur.execute("SELECT * FROM defunciones WHERE id=?", (id_reg,))
            reg = cur.fetchone()
            con.close()
            id_actual.set(reg[0])
            for i, campo in enumerate(campos, start=1):
                entries[campo].delete(0, END)
                entries[campo].insert(0, reg[i] if reg[i] else "")

    generar_vista_modulo("MÓDULO DE DEFUNCIONES", "defunciones", campos, guardar, actualizar, eliminar, cargar)

# =====================================================
# MENÚ LATERAL DE NAVEGACIÓN
# =====================================================
def boton_menu(texto, comando):
    Button(sidebar, text=texto, bg="#16213e", fg="white", activebackground="#0f3460", activeforeground="white", relief=FLAT, anchor=W, padx=20, pady=15, font=("Segoe UI", 11, "bold"), cursor="hand2", command=comando).pack(fill=X)

boton_menu("👶 NACIMIENTOS", manejar_nacimientos)
boton_menu("💍 MATRIMONIOS", manejar_matrimonios)
boton_menu("⚰ DEFUNCIONES", manejar_defunciones)

# Carga inicial por defecto (Modo Consulta Pública)
manejar_nacimientos()

ventana.mainloop()