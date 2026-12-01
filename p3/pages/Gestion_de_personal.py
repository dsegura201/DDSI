import streamlit as st
import functions as fn
import pandas as pd
from datetime import datetime

# Asumimos que la conexión ya existe en session_state
cursor = st.session_state.cursor

st.header("Gestión de Personal")

# --- CONFIGURACIÓN (Crear/Borrar Tablas) ---
with st.expander("⚙️ Configuración: Crear o Borrar Tablas"):
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Crear Tablas y Triggers", key="btn_crear_tablas"):
            fn.crear_tablas_personal(cursor) 
            st.success("Tablas creadas y Trigger de fechas activado.")
            
    with col2:
        if st.button("Borrar Tablas (Reset)", key="btn_borrar_tablas"):
            fn.borrar_tablas_personal(cursor)
            st.warning("Todas las tablas de personal han sido eliminadas.")

# --- PESTAÑAS ---
tab_registro, tab_baja, tab_modificar, tab_control, tab_horarios, tab_ver = st.tabs([
    "Registro Personal (RF3.1)",
    "Baja Personal (RF3.2)",
    "Modificar Datos (RF3.3)",
    "Control Laboral (RF3.4)",
    "Gestión Horarios (RF3.5)",
    "Ver Personal"
])

# ==============================================================================
# --- RF3.1: Registro de Personal (CON BLOQUEO LEGAL) ---
# ==============================================================================
with tab_registro:
    st.header("Alta de Nuevo Empleado")
    
    # 1. AVISO LEGAL Y CONSENTIMIENTO
    st.markdown("### 🔒 Protección de Datos y Privacidad")
    st.info("""
    **AVISO LEGAL OBLIGATORIO:**
    De conformidad con la normativa vigente de Protección de Datos (RGPD y LOPD-GDD):
    * **Responsable:** Gestión RRHH S.L.
    * **Finalidad:** Gestión administrativa, laboral y contable del personal.
    * **Derechos:** Puede ejercer sus derechos de acceso, rectificación y supresión.
    
    Para proceder al registro, debe aceptar explícitamente el tratamiento de estos datos.
    """)
    
    # Checkbox que actúa como llave
    acepta_rgpd = st.checkbox("✅ He leído y acepto la Política de Privacidad y el tratamiento de mis datos.")
    
    st.markdown("---")

    # 2. LÓGICA CONDICIONAL: Si no acepta, no ve el formulario
    if acepta_rgpd:
        st.success("Consentimiento verificado. Formulario habilitado.")
        
        # --- AQUÍ EMPIEZA TU FORMULARIO ORIGINAL (TABULADO A LA DERECHA) ---
        with st.form(key="form_registro_personal"):
            col1, col2 = st.columns(2)
            with col1:
                dni = st.text_input("DNI *", max_chars=9)
                nombre = st.text_input("Nombre *", max_chars=20)
                apellidos = st.text_input("Apellidos *", max_chars=40)
                telefono = st.text_input("Teléfono", max_chars=20)
                nss = st.text_input("Nº Seguridad Social *", max_chars=12)
            with col2:
                fecha_nac = st.date_input("Fecha de Nacimiento", value=datetime(1990, 1, 1))
                domicilio = st.text_input("Domicilio", max_chars=50)
                cargo = st.text_input("Cargo asociado", max_chars=30)
                tipo_trabajo = st.text_input("Tipo de trabajo", max_chars=30)
                num_cuenta = st.text_input("Número de Cuenta *", max_chars=34)
                fecha_contrato = st.date_input("Fecha de Contrato")

            submit_registro = st.form_submit_button(key="btn_registro")

            if submit_registro:
                errores = False
                # Validaciones
                if len(dni) != 9: # Validación simplificada, puedes poner la compleja si quieres
                    st.error("El DNI debe tener 9 caracteres.")
                    errores = True
                if len(nss) < 5: # Validación básica
                    st.error("El NSS parece incorrecto.")
                    errores = True
                if not nombre or not apellidos or not num_cuenta:
                    st.error("Nombre, Apellidos y Número de Cuenta son obligatorios.")
                    errores = True
                
                if not errores:
                    datos = {
                        "dni": dni.upper(), "nombre": nombre, "apellidos": apellidos,
                        "telefono": telefono, "nss": nss, "fecha_nac": fecha_nac,
                        "domicilio": domicilio, "cargo": cargo, "tipo_trabajo": tipo_trabajo,
                        "num_cuenta": num_cuenta, "fecha_contrato": fecha_contrato
                    }
                    resultado = fn.registrar_personal(cursor, datos)
                    if resultado == "OK":
                        st.success(f"Empleado {nombre} {apellidos} registrado con éxito.")
                    elif resultado == "DUPLICATE_DNI":
                        st.error("Error RS3.1.1: Ya existe un empleado con ese DNI.")
                    elif resultado == "DUPLICATE_NSS":
                        st.error("Error RS3.1.2: Ya existe un empleado con ese NSS.")
                    else:
                        st.error("Error desconocido al registrar.")
    else:
        # Mensaje si no ha marcado la casilla
        st.warning("⚠️ **ATENCIÓN:** El formulario de registro está oculto. Debe marcar la casilla de aceptación de privacidad arriba para desbloquearlo.")

# ==============================================================================
# --- RF3.2: Baja Personal ---
# ==============================================================================
with tab_baja:
    st.header("Baja de Empleado (Inhabilitación)")
    st.info("Nota: Esta acción no borra al empleado, cambiará su cargo a 'Inhabilitado'.")
    
    with st.form(key="form_baja_personal"):
        dni_baja = st.text_input("DNI del empleado a inhabilitar", max_chars=9)
        submit_baja = st.form_submit_button("Dar de Baja")
        
        if submit_baja:
            if len(dni_baja) != 9:
                st.error("Introduzca un DNI válido.")
            else:
                res = fn.baja_personal(cursor, dni_baja.upper())
                if res:
                    st.success(f"El empleado con DNI {dni_baja} ha sido marcado como 'Inhabilitado'.")
                else:
                    st.error("Error: El DNI no está registrado en la base de datos.")

# ==============================================================================
# --- RF3.3: Modificación de Personal ---
# ==============================================================================
with tab_modificar:
    st.header("Modificar Datos Empleado")
    st.info("Rellene SOLO los campos que quiera cambiar. Deje en blanco el resto para mantener el valor actual.")
    
    with st.form(key="form_modif_personal"):
        dni_mod = st.text_input("DNI del empleado (Identificador)", max_chars=9)
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        with col1:
            nuevo_tel = st.text_input("Nuevo Teléfono", max_chars=20)
            nuevo_domicilio = st.text_input("Nuevo Domicilio", max_chars=50)
            nuevo_cargo = st.text_input("Nuevo Cargo", max_chars=30)
        with col2:
            nueva_cuenta = st.text_input("Nueva Cuenta", max_chars=34)
            # value=None permite que el campo empiece vacío.
            nueva_fecha_contrato = st.date_input("Nueva Fecha Contrato", value=None)

        submit_mod = st.form_submit_button("Modificar Datos")

        if submit_mod:
            if len(dni_mod) != 9:
                st.error("Introduzca un DNI válido para buscar.")
            else:
                datos_mod = {
                    "telefono": nuevo_tel,
                    "domicilio": nuevo_domicilio,
                    "cargo": nuevo_cargo,
                    "numCuenta": nueva_cuenta,
                    "fecha_contrato": nueva_fecha_contrato
                }
                res = fn.modificar_personal(cursor, dni_mod.upper(), datos_mod)
                if res:
                    st.success(f"Datos del empleado {dni_mod} actualizados correctamente.")
                else:
                    st.error("Error: El DNI no existe o ocurrió un fallo en la base de datos.")

# ==============================================================================
# --- RF3.4: Control Laboral (Incidencias) ---
# ==============================================================================
with tab_control:
    st.header("Registro de Incidencias / Vacaciones")
    with st.form(key="form_control_laboral"):
        dni_inc = st.text_input("DNI Empleado", max_chars=9)
        tipo_inc = st.selectbox("Tipo de Incidencia", ["Ausencia", "Vacaciones", "Baja Médica", "Horas Extra"])
        
        c1, c2 = st.columns(2)
        f_inicio = c1.date_input("Fecha Inicio")
        f_fin = c2.date_input("Fecha Fin")
        
        observaciones = st.text_area("Observaciones", max_chars=100)
        
        submit_inc = st.form_submit_button("Registrar Incidencia")
        
        if submit_inc:
            if f_inicio > f_fin:
                st.error("La fecha de inicio no puede ser posterior al fin.")
            elif len(dni_inc) != 9:
                st.error("DNI inválido.")
            else:
                res = fn.registrar_incidencia(cursor, dni_inc.upper(), tipo_inc, f_inicio, f_fin, observaciones)
                if res:
                    st.success("Incidencia registrada.")
                else:
                    st.error("El empleado no existe o hubo un error en la BD.")

# ==============================================================================
# --- RF3.5: Gestión de Turnos y Horarios ---
# ==============================================================================
with tab_horarios:
    st.header("Asignación de Turnos")
    with st.form(key="form_horarios"):
        dni_hor = st.text_input("DNI Empleado", max_chars=9)
        fecha_turno = st.date_input("Fecha del Turno")
        
        c1, c2 = st.columns(2)
        hora_inicio = c1.time_input("Hora Inicio")
        hora_fin = c2.time_input("Hora Fin")
        
        tipo_turno = st.selectbox("Tipo de Turno", ["Mañana", "Tarde", "Noche", "Guardia"])
        
        submit_hor = st.form_submit_button("Asignar Horario")
        
        if submit_hor:
            if len(dni_hor) != 9:
                st.error("DNI inválido.")
            else:
                res = fn.asignar_horario(cursor, dni_hor.upper(), fecha_turno, hora_inicio, hora_fin, tipo_turno)
                if res:
                    st.success("Horario asignado con éxito.")
                else:
                    st.error("No se pudo asignar el horario (Verifique DNI).")

# ==============================================================================
# --- RF3.6: Ver Personal (Visualización Tablas) ---
# ==============================================================================
with tab_ver:
    st.header("Listado de Gestion de Personal")
    
    if st.button("Actualizar Todas las Listas"):
        
        # 1. TABLA PERSONAL
        with st.expander("👨‍💼 Tabla PERSONAL", expanded=True):
            try:
                cursor.execute("SELECT * FROM PERSONAL")
                rows = cursor.fetchall()
                if rows:
                    cols = [column[0] for column in cursor.description]
                    df = pd.DataFrame.from_records(rows, columns=cols)
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("No hay personal registrado.")
            except Exception as e:
                st.error(f"Error al consultar PERSONAL: {e}")

        # 2. TABLA HORARIOS
        with st.expander("📅 Tabla HORARIOS", expanded=False):
            try:
                cursor.execute("SELECT * FROM HORARIOS")
                rows = cursor.fetchall()
                if rows:
                    cols = [column[0] for column in cursor.description]
                    df = pd.DataFrame.from_records(rows, columns=cols)
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("No hay horarios registrados.")
            except Exception as e:
                st.error(f"Error al consultar HORARIOS: {e}")

        # 3. TABLA INCIDENCIAS
        with st.expander("⚠️ Tabla INCIDENCIAS (Bajas/Vacaciones)", expanded=False):
            try:
                cursor.execute("SELECT * FROM INCIDENCIA")
                rows = cursor.fetchall()
                if rows:
                    cols = [column[0] for column in cursor.description]
                    df = pd.DataFrame.from_records(rows, columns=cols)
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("No hay incidencias registradas.")
            except Exception as e:
                st.error(f"Error al consultar INCIDENCIA: {e}")