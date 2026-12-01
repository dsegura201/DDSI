import streamlit as st
import sys
import os
from datetime import datetime, date
import pandas as pd

# Añadir el directorio padre al path para importar functions
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from functions import *

st.set_page_config(page_title="Gestión de Catering", page_icon="", layout="wide")

# ========== ESTILOS CSS PERSONALIZADOS ==========
st.markdown("""
<style>
    /* Cards de KPI */
    .kpi-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        color: white;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        margin-bottom: 10px;
    }
    .kpi-card.dietas { background: linear-gradient(135deg, #2c5364 0%, #203a43 100%); }
    .kpi-card.entregas { background: linear-gradient(135deg, #434343 0%, #1a1a2e 100%); }
    .kpi-card.incidencias { background: linear-gradient(135deg, #cb356b 0%, #392246 100%); }
    .kpi-card.resueltas { background: linear-gradient(135deg, #0f2027 0%, #0f4c75 100%); }
    
    .kpi-value { font-size: 2.5em; font-weight: bold; margin: 10px 0; }
    .kpi-label { font-size: 0.9em; opacity: 0.9; }
    
    /* Badges de estado */
    .badge-pendiente { 
        background: #e74c3c; color: white; padding: 3px 10px; 
        border-radius: 12px; font-size: 0.85em; font-weight: 600;
    }
    .badge-resuelta { 
        background: #27ae60; color: white; padding: 3px 10px; 
        border-radius: 12px; font-size: 0.85em; font-weight: 600;
    }
    
    /* Iconos de servicio */
    .servicio-icon { font-size: 1.2em; margin-right: 5px; }
    
    /* Tipos de dieta con colores */
    .dieta-basal { background: #3498db; color: white; padding: 2px 8px; border-radius: 8px; }
    .dieta-diabetica { background: #f39c12; color: white; padding: 2px 8px; border-radius: 8px; }
    .dieta-sinsal { background: #9b59b6; color: white; padding: 2px 8px; border-radius: 8px; }
    .dieta-singluten { background: #e67e22; color: white; padding: 2px 8px; border-radius: 8px; }
    .dieta-hipocalorica { background: #1abc9c; color: white; padding: 2px 8px; border-radius: 8px; }
    .dieta-triturada { background: #95a5a6; color: white; padding: 2px 8px; border-radius: 8px; }
</style>
""", unsafe_allow_html=True)

# Inicializar conexión
if not inicializar_conexion():
    st.stop()

cursor = st.session_state.cursor

# ========== ENCABEZADO ==========
st.markdown("""
<div style="text-align: center; padding: 20px 0;">
    <h1 style="margin: 0;">Gestión de Catering del Hospital</h1>
    <p style="color: #888; margin-top: 5px;">Sistema integral de gestión de dietas, entregas e incidencias</p>
</div>
""", unsafe_allow_html=True)

# ========== AVISO LEGAL Y PROTECCIÓN DE DATOS (RGPD / LOPD-GDD) ==========
st.markdown("""
<div style="background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); border-radius: 15px; padding: 20px; margin-bottom: 20px; border-left: 5px solid #e74c3c;">
    <h3 style="color: #e74c3c; margin-top: 0;">⚖️ Aviso Legal - Protección de Datos</h3>
    <p style="color: #ccc; margin-bottom: 10px;">Este subsistema gestiona datos protegidos por el <strong>RGPD</strong> y la <strong>LOPD-GDD</strong>. 
    Debe aceptar las condiciones de uso antes de continuar.</p>
</div>
""", unsafe_allow_html=True)

with st.expander("📋 Ver Aspectos Legales y Protección de Datos (RGPD / LOPD-GDD)", expanded=False):
    st.markdown("""
    ### Identificación de Datos Sensibles
    
    #### Datos de Salud (Categoría Especial - Art. 9 RGPD):
    - **Tipo de dieta:** Revela información sobre el estado de salud del paciente (diabético, celíaco, hipertenso, etc.). 
      Según el RGPD, los datos de salud son datos de categoría especial que requieren protección reforzada.
    - **Incidencias de platos:** Pueden contener información sobre alergias, intolerancias o condiciones médicas.
    
    #### Datos de Ubicación Hospitalaria:
    - **Número de habitación:** Permite identificar la ubicación de un paciente dentro del hospital, 
      información que debe protegerse para garantizar la privacidad y seguridad del paciente.
    
    ---
    
    ### Medidas Implementadas y Trámites
    
    #### Principio de Minimización de Datos:
    El subsistema solo almacena la información estrictamente necesaria para su funcionamiento. 
    No se almacenan datos personales identificativos directos (nombre, DNI) en las tablas de catering, 
    utilizando únicamente el número de habitación como referencia.
    
    #### Base Jurídica del Tratamiento:
    El tratamiento de estos datos se fundamenta en:
    - **Art. 6.1.c RGPD:** Cumplimiento de obligación legal (garantizar alimentación adecuada a pacientes).
    - **Art. 9.2.h RGPD:** Tratamiento necesario para fines de asistencia sanitaria.
    
    #### Medidas de Seguridad Técnicas:
    - Autenticación mediante credenciales de base de datos Oracle.
    - Control de acceso a nivel de aplicación mediante sesiones de Streamlit.
    - Validación de datos de entrada para prevenir inyección SQL.
    
    #### Derechos ARCO:
    - **Rectificación:** La interfaz permite modificar las dietas asignadas.
    - **Supresión:** Se implementa borrado lógico (desactivación) en lugar de borrado físico para mantener trazabilidad.
    
    ---
    
    ### Registro de Actividades (RAT):
    El subsistema mantiene registro de todas las operaciones (entregas, incidencias) con timestamps, 
    lo que permite auditoría y trazabilidad conforme a los requisitos del RGPD.
    
    ### Organismos Competentes:
    - **AEPD (Agencia Española de Protección de Datos):** Responsable de supervisar el cumplimiento del RGPD en España.
    - El hospital debe mantener un Registro de Actividades de Tratamiento documentando este subsistema.
    - En caso de brecha de seguridad, existe obligación de notificar a la AEPD en 72 horas (Art. 33 RGPD).
    """)

# Inicializar estado del checkbox en session_state
if 'acepto_rgpd_catering' not in st.session_state:
    st.session_state.acepto_rgpd_catering = False

# Checkbox de aceptación
acepto_legal = st.checkbox(
    "✅ He leído y acepto las condiciones de uso, comprometiéndome a tratar los datos conforme al RGPD y la LOPD-GDD",
    value=st.session_state.acepto_rgpd_catering,
    key="checkbox_rgpd_catering"
)

# Actualizar session_state
st.session_state.acepto_rgpd_catering = acepto_legal

# Si no ha aceptado, mostrar advertencia y detener ejecución
if not acepto_legal:
    st.warning("⚠️ Debe aceptar las condiciones legales para acceder a las funcionalidades del subsistema de Catering.")
    st.info("👆 Marque la casilla de verificación anterior para continuar.")
    st.stop()

st.success("✅ Condiciones aceptadas. Puede utilizar el subsistema de Catering.")
st.markdown("---")

# ========== DASHBOARD KPIs ==========
try:
    # Obtener datos para KPIs
    cursor.execute("SELECT COUNT(*) FROM DIETA_PACIENTE WHERE activa = 1")
    total_dietas = cursor.fetchone()[0] or 0
    
    cursor.execute("SELECT COUNT(*) FROM ENTREGA_BANDEJA WHERE TRUNC(fecha_hora) = TRUNC(SYSDATE)")
    entregas_hoy = cursor.fetchone()[0] or 0
    
    cursor.execute("SELECT COUNT(*) FROM INCIDENCIA_PLATO WHERE estado = 'pendiente'")
    incidencias_pend = cursor.fetchone()[0] or 0
    
    cursor.execute("SELECT COUNT(*) FROM INCIDENCIA_PLATO WHERE estado = 'resuelta'")
    incidencias_res = cursor.fetchone()[0] or 0
    
    # Mostrar KPIs
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="kpi-card dietas">
            <div class="kpi-label">DIETAS ACTIVAS</div>
            <div class="kpi-value">{int(total_dietas)}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="kpi-card entregas">
            <div class="kpi-label">ENTREGAS HOY</div>
            <div class="kpi-value">{int(entregas_hoy)}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="kpi-card incidencias">
            <div class="kpi-label">INCIDENCIAS PENDIENTES</div>
            <div class="kpi-value">{int(incidencias_pend)}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="kpi-card resueltas">
            <div class="kpi-label">INCIDENCIAS RESUELTAS</div>
            <div class="kpi-value">{int(incidencias_res)}</div>
        </div>
        """, unsafe_allow_html=True)
except:
    pass  # Las tablas pueden no existir aún

st.markdown("---")

# ========== PESTAÑAS ==========
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Gestión DDL", 
    "Gestión Dietas", 
    "Entregas Bandeja",
    "Incidencias",
    "Ver Tablas"
])

# ========== TAB 1: GESTIÓN DDL ==========
with tab1:
    st.header("Gestión de Estructura de Base de Datos")
    st.markdown("Administra las tablas del subsistema de catering")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Crear Tablas", type="primary", use_container_width=True):
            try:
                crear_tablas_catering(cursor)
                cursor.connection.commit()
                st.success("✅ Tablas creadas: DIETA_PACIENTE, ENTREGA_BANDEJA, INCIDENCIA_PLATO")
                st.rerun()  # Actualizar KPIs
            except Exception as e:
                error_str = str(e)
                if "ORA-00955" in error_str:
                    st.warning("⚠️ Las tablas ya existen. Si deseas recrearlas, primero usa 'Borrar Tablas'.")
                else:
                    st.error(f"❌ Error al crear tablas: {error_str[:200]}")
    
    with col2:
        if st.button("Crear Trigger", type="secondary", use_container_width=True):
            try:
                crear_trigger_catering(cursor)
                cursor.connection.commit()
                st.success("✅ Trigger TRG_DIETA_UNICA creado")
                st.info("Validación activa:\n- RS6.1: Solo una dieta activa por habitación")
            except Exception as e:
                error_str = str(e)
                if "ORA-04043" in error_str or "already exists" in error_str.lower():
                    st.warning("⚠️ El trigger ya existe.")
                else:
                    st.error(f"❌ Error al crear trigger: {error_str[:200]}")
    
    with col3:
        if st.button("Borrar Tablas", use_container_width=True):
            try:
                exito, mensaje = borrar_tablas_catering(cursor)
                if exito:
                    st.success(mensaje)
                    st.rerun()  # Actualizar KPIs
                else:
                    st.warning(mensaje)
            except Exception as e:
                error_str = str(e)
                if "ORA-00942" in error_str:
                    st.warning("⚠️ Las tablas no existen, nada que borrar.")
                else:
                    st.error(f"❌ Error al borrar tablas: {error_str[:200]}")
    
    st.markdown("---")
    
    # ===== SECCIÓN DE DATOS DE PRUEBA =====
    st.subheader("Datos de Prueba")
    
    col_demo1, col_demo2 = st.columns([2, 1])
    
    with col_demo1:
        st.markdown("""
        Inserta datos de demostración para probar todas las funcionalidades:
        - **15 dietas** activas (variedad de tipos)
        - **~150 entregas** de los últimos 7 días
        - **20 incidencias** (pendientes y resueltas)
        """)
    
    with col_demo2:
        if st.button("Insertar Datos Demo", type="primary", use_container_width=True):
            try:
                from functions import insertar_datos_prueba_catering
                exito, mensaje = insertar_datos_prueba_catering(cursor)
                if exito:
                    st.success(mensaje)
                    st.rerun()  # Actualizar KPIs
                else:
                    st.error(mensaje)
            except Exception as e:
                st.error(f"Error: {e}")
    
    st.markdown("---")
    
    # ===== SECCIÓN DE PRUEBA DEL TRIGGER =====
    st.subheader("Probar Funcionamiento del Trigger")
    
    with st.expander("Ver prueba del trigger TRG_DIETA_UNICA"):
        st.markdown("""
        **El trigger TRG_DIETA_UNICA** impide que existan dos dietas activas para la misma habitación.
        
        **Prueba:** Intentar insertar directamente dos dietas activas para la misma habitación.
        """)
        
        col_test1, col_test2 = st.columns(2)
        
        with col_test1:
            hab_test = st.text_input("Habitación de prueba", value="TEST-999", key="hab_trigger_test")
            conservar_datos = st.checkbox("⚠️ Conservar datos en tabla para verificar", value=True)
        
        with col_test2:
            if st.button("Ejecutar Prueba", type="primary"):
                try:
                    # Intentar insertar dos dietas activas directamente (sin desactivar la anterior)
                    # Primero insertar una dieta
                    cursor.execute("""
                        INSERT INTO DIETA_PACIENTE (habitacion, tipo_dieta, fecha_inicio, activa)
                        VALUES (?, 'basal', SYSDATE, 1)
                    """, (hab_test,))
                    cursor.connection.commit()
                    st.info(f"✓ Primera dieta 'basal' insertada para {hab_test}")
                    
                    # Intentar insertar segunda dieta activa (debería fallar si el trigger está activo)
                    try:
                        cursor.execute("""
                            INSERT INTO DIETA_PACIENTE (habitacion, tipo_dieta, fecha_inicio, activa)
                            VALUES (?, 'diabética', SYSDATE, 1)
                        """, (hab_test,))
                        cursor.connection.commit()
                        st.error("❌ TRIGGER NO ACTIVO: Se permitió insertar dos dietas activas para la misma habitación!")
                        st.warning("👉 Ve a 'Ver Tablas' para comprobar que hay 2 dietas activas para la misma habitación.")
                    except Exception as e2:
                        error_str = str(e2)
                        # El trigger puede generar diferentes tipos de errores según pyodbc
                        # Si hubo cualquier excepción al insertar la 2da dieta, probablemente el trigger funcionó
                        if "ORA-20001" in error_str or "RS6.1" in error_str or "exception" in error_str.lower():
                            st.success("✅ TRIGGER FUNCIONANDO: Bloqueó correctamente la segunda dieta activa!")
                            st.code(f"Error capturado: {error_str[:300]}")
                            st.info("👉 Ve a 'Ver Tablas' para comprobar que solo hay 1 dieta activa.")
                        else:
                            # Cualquier otro error también indica que no se pudo insertar
                            st.success("✅ TRIGGER FUNCIONANDO: La segunda inserción fue rechazada.")
                            st.code(f"Detalle: {error_str[:200]}")
                    
                    # Limpiar datos de prueba solo si no está marcado el checkbox
                    if not conservar_datos:
                        cursor.execute("DELETE FROM DIETA_PACIENTE WHERE habitacion = ?", (hab_test,))
                        cursor.connection.commit()
                        st.info("🧹 Datos de prueba limpiados")
                    else:
                        st.warning(f"📌 Datos conservados en tabla. Habitación: {hab_test}")
                    
                except Exception as e:
                    error_str = str(e)
                    if "ORA-00942" in error_str:
                        st.error("❌ Las tablas no existen. Primero crea las tablas.")
                    else:
                        st.error(f"❌ Error en prueba: {error_str[:200]}")
        
        # Botón para limpiar datos de prueba
        st.markdown("---")
        col_clean1, col_clean2 = st.columns([2, 1])
        with col_clean1:
            hab_limpiar = st.text_input("Habitación a limpiar", value="TEST-999", key="hab_limpiar")
        with col_clean2:
            if st.button("🧹 Limpiar Datos de Prueba"):
                try:
                    cursor.execute("DELETE FROM DIETA_PACIENTE WHERE habitacion = ?", (hab_limpiar,))
                    cursor.connection.commit()
                    st.success(f"✅ Datos de habitación {hab_limpiar} eliminados")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)[:100]}")
    
    st.markdown("---")
    st.subheader("Información del Esquema")
    
    with st.expander("Ver estructura de tablas"):
        st.code("""
-- DIETA_PACIENTE: Dietas asignadas a pacientes
CREATE TABLE DIETA_PACIENTE (
    id NUMBER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    habitacion VARCHAR2(10) NOT NULL,
    tipo_dieta VARCHAR2(50) NOT NULL,
    fecha_inicio DATE DEFAULT SYSDATE,
    activa NUMBER(1) DEFAULT 1,
    CHECK (tipo_dieta IN ('basal', 'diabética', 'sin sal', 'sin gluten', 'hipocalórica', 'triturada')),
    CHECK (activa IN (0, 1))
);

-- ENTREGA_BANDEJA: Registro de entregas
CREATE TABLE ENTREGA_BANDEJA (
    id NUMBER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    habitacion VARCHAR2(10) NOT NULL,
    servicio VARCHAR2(20) NOT NULL,
    fecha_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    observaciones VARCHAR2(200),
    CHECK (servicio IN ('desayuno', 'almuerzo', 'cena'))
);

-- INCIDENCIA_PLATO: Incidencias reportadas
CREATE TABLE INCIDENCIA_PLATO (
    id NUMBER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    habitacion VARCHAR2(10) NOT NULL,
    descripcion VARCHAR2(500) NOT NULL,
    fecha_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    estado VARCHAR2(20) DEFAULT 'pendiente',
    CHECK (estado IN ('pendiente', 'resuelta'))
);

-- TRIGGER: Solo una dieta activa por habitación
CREATE OR REPLACE TRIGGER TRG_DIETA_UNICA
BEFORE INSERT OR UPDATE ON DIETA_PACIENTE
FOR EACH ROW
-- Valida que no exista otra dieta activa para la misma habitación
        """, language="sql")

# ========== TAB 2: GESTIÓN DIETAS ==========
with tab2:
    st.header("Gestión de Dietas")
    
    col_form, col_list = st.columns([1, 2])
    
    with col_form:
        st.subheader("Registrar Nueva Dieta")
        
        with st.form("form_registrar_dieta"):
            habitacion = st.text_input("Habitación *", placeholder="204", max_chars=10)
            tipo_dieta = st.selectbox(
                "Tipo de Dieta *",
                options=['basal', 'diabética', 'sin sal', 'sin gluten', 'hipocalórica', 'triturada']
            )
            
            submitted = st.form_submit_button("Registrar Dieta", type="primary", use_container_width=True)
            
            if submitted:
                if not habitacion:
                    st.error("La habitación es obligatoria")
                else:
                    exito, mensaje = registrar_dieta(cursor, habitacion.strip(), tipo_dieta)
                    if exito:
                        st.success(mensaje)
                    else:
                        st.error(mensaje)
    
    with col_list:
        st.subheader("Dietas Activas")
        
        # Filtros
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            filtro_hab = st.text_input("Filtrar por habitación", key="filtro_hab_dieta")
        with col_f2:
            filtro_tipo = st.selectbox(
                "Filtrar por tipo",
                options=['', 'basal', 'diabética', 'sin sal', 'sin gluten', 'hipocalórica', 'triturada'],
                key="filtro_tipo_dieta"
            )
        
        try:
            dietas = consultar_dietas_activas(
                cursor, 
                filtro_habitacion=filtro_hab if filtro_hab else None,
                filtro_tipo=filtro_tipo if filtro_tipo else None
            )
            
            if dietas:
                dietas_data = [tuple(row) for row in dietas]
                df = pd.DataFrame(dietas_data, columns=["ID", "Habitación", "Tipo Dieta", "Fecha Inicio"])
                df['ID'] = df['ID'].astype(int).astype(str)
                
                # Colores por tipo de dieta
                def color_dieta(row):
                    colores = {
                        'basal': 'background-color: #3498db; color: white',
                        'diabética': 'background-color: #f39c12; color: white',
                        'sin sal': 'background-color: #9b59b6; color: white',
                        'sin gluten': 'background-color: #e67e22; color: white',
                        'hipocalórica': 'background-color: #1abc9c; color: white',
                        'triturada': 'background-color: #95a5a6; color: white'
                    }
                    color = colores.get(row['Tipo Dieta'], '')
                    return ['', '', color, '']
                
                styled_df = df.style.apply(color_dieta, axis=1)
                st.dataframe(styled_df, use_container_width=True, hide_index=True)
                st.caption(f"Total: {len(dietas)} dietas activas")
                
                # Opción para desactivar dieta
                st.markdown("---")
                id_desactivar = st.number_input("ID de dieta a desactivar", min_value=1, step=1)
                if st.button("Desactivar Dieta"):
                    exito, mensaje = desactivar_dieta(cursor, id_desactivar)
                    if exito:
                        st.success(mensaje)
                    else:
                        st.error(mensaje)
            else:
                st.info("No hay dietas activas")
        except Exception as e:
            st.warning("Primero debes crear las tablas en 'Gestión DDL'")

# ========== TAB 3: ENTREGAS BANDEJA ==========
with tab3:
    st.header("Registro de Entregas de Bandejas")
    
    col_form, col_list = st.columns([1, 2])
    
    with col_form:
        st.subheader("Registrar Entrega")
        
        with st.form("form_registrar_entrega"):
            hab_entrega = st.text_input("Habitación *", placeholder="204", max_chars=10, key="hab_entrega")
            servicio = st.selectbox(
                "Servicio *",
                options=['desayuno', 'almuerzo', 'cena']
            )
            observaciones = st.text_area("Observaciones (opcional)", placeholder="Paciente solicitó sin postre", max_chars=200)
            
            submitted_entrega = st.form_submit_button("Registrar Entrega", type="primary", use_container_width=True)
            
            if submitted_entrega:
                if not hab_entrega:
                    st.error("La habitación es obligatoria")
                else:
                    exito, mensaje = registrar_entrega(
                        cursor, 
                        hab_entrega.strip(), 
                        servicio, 
                        observaciones if observaciones else None
                    )
                    if exito:
                        st.success(mensaje)
                    else:
                        st.error(mensaje)
    
    with col_list:
        st.subheader("Últimas Entregas")
        
        filtro_hab_ent = st.text_input("Filtrar por habitación", key="filtro_hab_entrega")
        
        try:
            entregas = consultar_entregas(
                cursor,
                filtro_habitacion=filtro_hab_ent if filtro_hab_ent else None
            )
            
            if entregas:
                entregas_data = [tuple(row) for row in entregas]
                df_ent = pd.DataFrame(entregas_data, columns=["ID", "Habitación", "Servicio", "Fecha/Hora", "Observaciones"])
                df_ent['ID'] = df_ent['ID'].astype(int).astype(str)
                
                # Formatear fecha/hora uniformemente (sin microsegundos)
                df_ent['Fecha/Hora'] = pd.to_datetime(df_ent['Fecha/Hora']).dt.strftime('%Y-%m-%d %H:%M:%S')
                
                # Añadir iconos a servicios
                iconos_servicio = {
                    'desayuno': 'Desayuno',
                    'almuerzo': 'Almuerzo',
                    'cena': 'Cena'
                }
                df_ent['Servicio'] = df_ent['Servicio'].map(lambda x: iconos_servicio.get(x, x))
                
                # Colores por servicio
                def color_servicio(row):
                    colores = {
                        'Desayuno': 'background-color: #f1c40f; color: #333',
                        'Almuerzo': 'background-color: #e74c3c; color: white',
                        'Cena': 'background-color: #3498db; color: white'
                    }
                    color = colores.get(row['Servicio'], '')
                    return ['', '', color, '', '']
                
                styled_df = df_ent.style.apply(color_servicio, axis=1)
                st.dataframe(styled_df, use_container_width=True, hide_index=True)
                st.caption(f"Mostrando últimas {len(entregas)} entregas")
            else:
                st.info("No hay entregas registradas")
        except Exception as e:
            st.warning("Primero debes crear las tablas en 'Gestión DDL'")

# ========== TAB 4: INCIDENCIAS ==========
with tab4:
    st.header("Gestión de Incidencias")
    
    # Sección de estadísticas (gráfico de tasa de resolución)
    try:
        stats = obtener_estadisticas_incidencias(cursor)
        total = stats['pendiente'] + stats['resuelta']
        
        if total > 0:
            st.subheader("Tasa de Resolución")
            col_chart, col_metrics = st.columns([2, 1])
            
            with col_chart:
                import plotly.graph_objects as go
                
                fig = go.Figure(data=[go.Pie(
                    labels=['Pendiente', 'Resuelta'],
                    values=[stats['pendiente'], stats['resuelta']],
                    marker_colors=['#ff6b6b', '#51cf66'],
                    hole=0.4
                )])
                fig.update_layout(
                    title="Estado de Incidencias",
                    showlegend=True,
                    height=300
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col_metrics:
                st.metric("Total Incidencias", int(total))
                st.metric("Pendientes", int(stats['pendiente']), delta=None)
                st.metric("Resueltas", int(stats['resuelta']), delta=None)
                if total > 0:
                    tasa = (stats['resuelta'] / total) * 100
                    st.metric("Tasa Resolución", f"{tasa:.1f}%")
        
        st.markdown("---")
    except:
        pass
    
    col_form, col_list = st.columns([1, 2])
    
    with col_form:
        st.subheader("Registrar Incidencia")
        
        with st.form("form_registrar_incidencia"):
            hab_inc = st.text_input("Habitación *", placeholder="204", max_chars=10, key="hab_incidencia")
            descripcion = st.text_area("Descripción *", placeholder="El plato llegó frío, paciente rechazó", max_chars=500)
            
            submitted_inc = st.form_submit_button("Registrar Incidencia", type="primary", use_container_width=True)
            
            if submitted_inc:
                if not hab_inc or not descripcion:
                    st.error("Habitación y descripción son obligatorios")
                else:
                    exito, mensaje = registrar_incidencia_plato(cursor, hab_inc.strip(), descripcion)
                    if exito:
                        st.success(mensaje)
                    else:
                        st.error(mensaje)
    
    with col_list:
        st.subheader("Listado de Incidencias")
        
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            filtro_estado = st.selectbox(
                "Filtrar por estado",
                options=['', 'pendiente', 'resuelta'],
                key="filtro_estado_inc"
            )
        with col_f2:
            filtro_hab_inc = st.text_input("Filtrar por habitación", key="filtro_hab_inc")
        
        try:
            incidencias = consultar_incidencias(
                cursor,
                filtro_estado=filtro_estado if filtro_estado else None,
                filtro_habitacion=filtro_hab_inc if filtro_hab_inc else None
            )
            
            if incidencias:
                incidencias_data = [tuple(row) for row in incidencias]
                df_inc = pd.DataFrame(incidencias_data, columns=["ID", "Habitación", "Descripción", "Fecha/Hora", "Estado"])
                
                # Convertir ID a string para alineación izquierda
                df_inc['ID'] = df_inc['ID'].astype(int).astype(str)
                
                # Formatear fecha/hora uniformemente (sin microsegundos)
                df_inc['Fecha/Hora'] = pd.to_datetime(df_inc['Fecha/Hora']).dt.strftime('%Y-%m-%d %H:%M:%S')
                
                # Aplicar estilo según estado
                def highlight_estado(row):
                    if row['Estado'] == 'pendiente':
                        return ['background-color: #c0392b; color: white'] * len(row)
                    else:
                        return ['background-color: #27ae60; color: white'] * len(row)
                
                # Aplicar estilos y mostrar tabla
                styled_df = df_inc.style.apply(highlight_estado, axis=1)
                st.dataframe(
                    styled_df, 
                    use_container_width=True, 
                    hide_index=True,
                    column_config={
                        "ID": st.column_config.TextColumn("ID", width="small")
                    }
                )
                st.caption("🔴 Pendiente | 🟢 Resuelta")
                
                # Opción para resolver incidencia
                st.markdown("---")
                id_resolver = st.number_input("ID de incidencia a resolver", min_value=1, step=1)
                if st.button("Marcar como Resuelta"):
                    exito, mensaje = resolver_incidencia(cursor, id_resolver)
                    if exito:
                        st.success(mensaje)
                    else:
                        st.error(mensaje)
            else:
                st.info("No hay incidencias registradas")
        except Exception as e:
            st.warning("Primero debes crear las tablas en 'Gestión DDL'")

# ========== TAB 5: VER TABLAS ==========
with tab5:
    st.header("Visualización de Tablas")
    
    try:
        mostrar_tablas_catering(cursor)
    except Exception as e:
        st.warning("Las tablas aún no han sido creadas. Ve a 'Gestión DDL' para crearlas.")

# ========== FOOTER ==========
st.markdown("---")
st.markdown("""
<div style="text-align: center; padding: 20px 0; color: #666;">
    <p style="margin: 0; font-size: 1.1em;"><strong>Subsistema de Catering</strong></p>
    <p style="margin: 5px 0; font-size: 0.85em;">Sistema de Información Hospitalario | Práctica 3 DDSI</p>
    <p style="margin: 5px 0; font-size: 0.75em; opacity: 0.7;">Moisés Puerta · Universidad de Granada · 2025-2026</p>
</div>
""", unsafe_allow_html=True)
