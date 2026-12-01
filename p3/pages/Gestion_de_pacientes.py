import streamlit as st
import functions as fn
import pandas as pd
import datetime

# ==============================================================================
# 1. INICIALIZACIÓN Y CONEXIÓN
# ==============================================================================
# Verificar conexión al entrar (Vital para evitar errores si recargas la página)
if not fn.inicializar_conexion():
    st.stop()

cursor = st.session_state.cursor
connection = st.session_state.connection

st.title("🩺 Gestión de Pacientes")

# ==============================================================================
# 2. ADMINISTRACIÓN (Opcional)
# ==============================================================================
with st.expander("🛠️ Opciones de Administrador (Borrar/Crear Tablas)"):
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🗑️ Borrar Tablas"):
            fn.borrartablas(cursor)
            connection.commit()
            st.warning("Tablas borradas.")
    with col2:
        if st.button("✅ Crear Tablas"):
            fn.creartablas(cursor)
            connection.commit()
            st.success("Tablas creadas.")
    with col3:
        # BOTÓN PARA ACTIVAR
        if st.button("⛔ Activar Límite"):
            ok, msg = fn.crear_trigger_limite_sala(cursor)
            if ok: st.success(msg)
            else: st.error(msg)
            
        # BOTÓN PARA DESACTIVAR (NUEVO)
        if st.button("🔓 Quitar Límite"):
            try:
                cursor.execute("DROP TRIGGER trg_limite_sala")
                cursor.connection.commit()
                st.info("Regla eliminada. Ahora caben pacientes infinitos.")
            except:
                st.warning("La regla no estaba activa.")

st.divider()

# ==============================================================================
# 2.5 AVISO LEGAL + CONSENTIMIENTO (RGPD)
# ==============================================================================
st.markdown("### 🔒 Protección de Datos y Privacidad")
st.info("""
**PROTECCIÓN DE DATOS Y ASPECTOS LEGALES**

El desarrollo del Sistema de Información Hospitalario cumple con la normativa vigente en materia de protección de datos (RGPD y LOPDGDD).

**Responsabilidad y Trámites**  
El Hospital actúa como Responsable del Tratamiento. En cumplimiento con el principio de responsabilidad proactiva:
* Se mantiene un **Registro de Actividades de Tratamiento (RAT)** de carácter interno, según exige la Agencia Española de Protección de Datos (AEPD), donde se detallan los tipos de datos tratados (pacientes, empleados, proveedores).
* Se ha designado un **Delegado de Protección de Datos (DPO)** como punto de contacto con la autoridad de control.

**Identificación de Datos y Medidas**
* **Datos Sensibles:** Se han identificado los datos de salud (Nivel Alto) y datos identificativos de pacientes.
* **Interfaz de Usuario:** Todas las pantallas de recogida de datos incluyen cláusulas informativas ("primera capa") donde se informa al usuario de la finalidad del tratamiento y sus derechos ARCO (Acceso, Rectificación, Cancelación y Oposición).

Para proceder, debe aceptar explícitamente el tratamiento de estos datos.
""")

acepta_rgpd = st.checkbox("✅ He leído y acepto la Política de Privacidad y el tratamiento de mis datos.")
st.markdown("---")

# SI NO ACEPTA RGPD, BLOQUEAMOS TODO
if not acepta_rgpd:
    st.warning("⚠️ Debes aceptar el aviso legal para habilitar la gestión de pacientes.")
    st.stop()

st.success("✅ Consentimiento verificado. Módulo habilitado.")
st.markdown("---")

# ==============================================================================
# 3. PESTAÑAS DE REQUISITOS FUNCIONALES
# ==============================================================================
# Definimos las 5 pestañas del sistema
tab_alta, tab_mod, tab_consulta, tab_ingreso, tab_listado = st.tabs([
    "1️⃣ Alta Paciente", 
    "2️⃣ Modificar", 
    "3️⃣ Consultar Ficha", 
    "4️⃣ Ingreso/Alta", 
    "5️⃣ Listados"
])

# ------------------------------------------------------------------------------
# PESTAÑA 1: ALTA DE PACIENTE (RF 1.1)
# ------------------------------------------------------------------------------

with tab_alta:
    st.subheader("Registrar Nuevo Paciente")
    
    # CLAVE ÚNICA 1: "form_registro_rf1"
    with st.form("form_registro_rf1"):
        c_nss = st.text_input("Nº Seguridad Social (PK)", max_chars=12)
        c_dni = st.text_input("DNI",max_chars=9)
        c_nom = st.text_input("Nombre",max_chars=20)
        c_ape = st.text_input("Apellidos",max_chars=40)
        c_tlf = st.text_input("Teléfono",max_chars=20)
        c_dir = st.text_input("Dirección",max_chars=100)
        c_fnac = st.date_input("Fecha Nacimiento", value=datetime.date(2000,1,1))
    
        submit_alta = st.form_submit_button("💾 Guardar Paciente")
    
        if submit_alta:
            if not c_nss or not c_dni:
                st.warning("⚠️ NSS y DNI son obligatorios.")
            else:
                ok, msg = fn.registrar_paciente(cursor, c_nss, c_dni, c_nom, c_ape, c_tlf, c_dir, c_fnac)
                if ok: st.success(msg)
                else: st.error(msg)

# ------------------------------------------------------------------------------
# PESTAÑA 2: MODIFICAR DATOS (RF 1.3)
# ------------------------------------------------------------------------------
with tab_mod:
    st.subheader("Modificar Datos de Contacto")
    
    # CLAVE ÚNICA 2: "form_modificar_rf3"
    with st.form("form_modificar_rf3"):
        mod_nss = st.text_input("NSS del Paciente a modificar",max_chars=12)
        mod_tlf = st.text_input("Nuevo Teléfono",max_chars=20)
        mod_dir = st.text_input("Nueva Dirección",max_chars=100)
        
        submit_mod = st.form_submit_button("🔄 Actualizar Datos")
        
        if submit_mod:
            if not mod_nss:
                st.warning("⚠️ Introduce el NSS.")
            else:
                fn.modificar_paciente(cursor, mod_nss, mod_tlf, mod_dir)
                connection.commit()
                st.success("Datos actualizados correctamente.")

# ------------------------------------------------------------------------------
# PESTAÑA 3: CONSULTAR FICHA (RF 1.2)
# ------------------------------------------------------------------------------
with tab_consulta:
    st.subheader("Consultar Ficha Médica Completa")
    
    col_search, col_btn = st.columns([3, 1])
    with col_search:
        search_nss = st.text_input("Introduzca el NSS del Paciente",max_chars=12)
    with col_btn:
        st.write("") # Espacio estético
        st.write("")
        btn_buscar = st.button("🔍 Buscar")

    if btn_buscar and search_nss:
        datos_paciente, historial = fn.obtener_ficha_medica(cursor, search_nss)

        if datos_paciente:
            # Mostrar tarjeta de datos personales
            # Nota: Accedemos por índice numérico (0=NSS, 1=DNI...) o por nombre si usas row_factory
            # Para evitar errores, usamos índices numéricos estándar de tu tabla:
            # 0:NSS, 1:DNI, 2:Nombre, 3:Apellidos, 4:Tlf, 5:Dir, 6:Fnac
            st.success(f"Paciente: {datos_paciente[2]} {datos_paciente[3]}")
            
            with st.container(border=True):
                c1, c2, c3 = st.columns(3)
                c1.markdown(f"**DNI:** {datos_paciente[1]}")
                c1.markdown(f"**NSS:** {datos_paciente[0]}")
                c2.markdown(f"**Teléfono:** {datos_paciente[4]}")
                c2.markdown(f"**Dirección:** {datos_paciente[5]}")
                c3.markdown(f"**Nacimiento:** {datos_paciente[6]}")

            st.divider()
            st.subheader("📂 Historial de Ingresos")
            
            if historial:
                df_hist = pd.DataFrame.from_records(
                    historial, 
                    columns=["ID Ingreso", "Fecha", "Sala", "Motivo", "Estado"]
                )
                st.dataframe(df_hist, use_container_width=True, hide_index=True)
            else:
                st.info("No hay ingresos registrados.")
        else:
            st.error("❌ Paciente no encontrado.")

# ------------------------------------------------------------------------------
# PESTAÑA 4: GESTIÓN DE INGRESOS (RF 1.4)
# ------------------------------------------------------------------------------
with tab_ingreso:
   
    st.subheader("Gestión de Ingresos y Altas")
    
    tipo_operacion = st.radio("Acción:", ["🏥 Registrar Nuevo Ingreso", "👋 Dar de Alta (Salida)"], horizontal=True)
    st.divider()

    if tipo_operacion == "🏥 Registrar Nuevo Ingreso":
        st.info("Abriendo nuevo episodio clínico (Estado: Ingresado)")
        
        # CLAVE ÚNICA 3: "form_nuevo_ingreso_rf4"
        with st.form("form_nuevo_ingreso_rf4"):
            ing_nss = st.text_input("NSS del Paciente",max_chars=12)
            ing_id = st.text_input("ID del Ingreso (Nuevo)")
            ing_fecha = st.date_input("Fecha de Ingreso")
            ing_sala = st.text_input("Sala / Cama")
            ing_motivo = st.text_area("Motivo del Ingreso")
            
            submit_ingreso = st.form_submit_button("✅ Registrar Entrada")
            
            if submit_ingreso:
                if not ing_nss or not ing_id:
                    st.warning("⚠️ NSS e ID son obligatorios.")
                else:
                    ok, msg = fn.registrar_nuevo_ingreso(cursor, ing_id, ing_nss, ing_fecha, ing_motivo, ing_sala)
                    if ok: st.success(msg)
                    else: st.error(msg)

    else: # Opción DAR DE ALTA
        st.warning("Esta opción cerrará el ingreso activo (Estado -> Alta)")
        
        # CLAVE ÚNICA 4: "form_dar_alta_rf4"
        with st.form("form_dar_alta_rf4"):
            alta_nss = st.text_input("NSS del Paciente a dar de alta",max_chars=12)
            
            submit_alta = st.form_submit_button("✅ Tramitar Alta Médica")
            
            if submit_alta:
                if not alta_nss:
                    st.warning("⚠️ Debe introducir el NSS.")
                else:
                    ok, msg = fn.registrar_alta_medica(cursor, alta_nss)
                    if ok: 
                        st.success(msg)
                       # st.balloons()
                    else: 
                        st.error(msg)

# ------------------------------------------------------------------------------
# PESTAÑA 5: LISTADOS (RF 1.5)
# ------------------------------------------------------------------------------
with tab_listado:
    st.subheader("Listado de Pacientes por Estado Actual")
    
    col_filtro, col_boton = st.columns([3,1])
    with col_filtro:
        estado_filter = st.selectbox("Seleccione Estado", ["Ingresado", "Alta"])
    with col_boton:
        st.write("")
        st.write("")
        btn_listar = st.button("📋 Generar Listado")

    if btn_listar:
        # Llama a la función mejorada que filtra solo el último episodio
        res = fn.obtener_listado_estado(cursor, estado_filter)
        
        if res:
            st.success(f"Pacientes encontrados: {len(res)}")
            df = pd.DataFrame.from_records(
                res, 
                columns=["Nombre", "Apellidos", "Fecha (Última)", "Sala", "Motivo"]
            )
            st.table(df)
        else:
            st.warning(f"No hay pacientes actualmente en estado '{estado_filter}'.")
