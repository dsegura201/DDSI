import streamlit as st
import sys
import os
from datetime import datetime, timedelta

# Añadir el directorio padre al path para importar functions
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from functions import *

st.set_page_config(page_title="Gestión de Medicamentos", page_icon="💊", layout="wide")

# Inicializar conexión
if not inicializar_conexion():
    st.stop()

cursor = st.session_state.cursor

# ========== ENCABEZADO ==========
st.title("Gestión de Medicamentos y Stock")
st.markdown("---")

# ========== AVISO LEGAL + CONSENTIMIENTO (RGPD) ==========
st.markdown("### 🔒 Protección de Datos y Privacidad")
st.info("""
**4.4. PROTECCIÓN DE DATOS Y ASPECTOS LEGALES**

El desarrollo del Sistema de Información Hospitalario cumple con la normativa vigente en materia de protección de datos (RGPD y LOPDGDD).

**4.4.1. Responsabilidad y Trámites**  
El Hospital actúa como Responsable del Tratamiento. En cumplimiento con el principio de responsabilidad proactiva:
* Se mantiene un **Registro de Actividades de Tratamiento (RAT)** de carácter interno, según exige la Agencia Española de Protección de Datos (AEPD), donde se detallan los tipos de datos tratados (pacientes, empleados, proveedores).
* Se ha designado un **Delegado de Protección de Datos (DPO)** como punto de contacto con la autoridad de control.

**4.4.2. Identificación de Datos y Medidas**
* **Datos Sensibles:** Se han identificado los datos de salud (Nivel Alto) y datos identificativos de empleados y usuarios.
* **Interfaz de Usuario:** Todas las pantallas de recogida de datos incluyen cláusulas informativas ("primera capa") donde se informa al usuario de la finalidad del tratamiento y sus derechos ARCO (Acceso, Rectificación, Cancelación y Oposición).

Para proceder, debe aceptar explícitamente el tratamiento de estos datos.
""")

acepta_rgpd = st.checkbox("✅ He leído y acepto la Política de Privacidad y el tratamiento de mis datos.")
st.markdown("---")

# ========== BLOQUEO SI NO ACEPTA RGPD ==========
if not acepta_rgpd:
    st.warning("⚠️ Debes aceptar el aviso legal para habilitar la gestión de medicamentos.")
    st.stop()

st.success("✅ Consentimiento verificado. Módulo habilitado.")
st.markdown("---")

# ========== PESTAÑAS ==========
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Gestión DDL", 
    "Registrar Medicamento", 
    "Añadir Lote Nuevo",
    "Gestión de Stock",
    "Consultas y Reportes",
    "Ver Tablas"
])

# ========== TAB 1: GESTIÓN DDL ==========
with tab1:
    st.header("Gestión de Estructura de Base de Datos")
    st.markdown("Administra las tablas del subsistema de medicamentos")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Crear Tablas", type="primary", use_container_width=True):
            try:
                crear_tablas_medicamentos(cursor)
                cursor.connection.commit()
                st.success("Tablas creadas correctamente: MEDICAMENTOS, STOCK, MOVIMIENTOS")
            except Exception as e:
                st.error(f"Error al crear tablas: {e}")
    
    with col2:
        if st.button("Crear Triggers", type="secondary", use_container_width=True):
            try:
                crear_triggers_medicamentos(cursor)
                cursor.connection.commit()
                st.success("Trigger TRG_VALIDAR_STOCK creado correctamente")
                st.info("Validaciones activas:\n- RS4.3: Stock no negativo\n- RS4.4: Fecha caducidad futura para nuevo stock")
            except Exception as e:
                st.error(f"Error al crear triggers: {e}")
    
    with col3:
        if st.button("Borrar Tablas", use_container_width=True):
            try:
                exito, mensaje = borrar_tablas_medicamentos(cursor)
                if exito:
                    st.success(mensaje)
                else:
                    st.warning(mensaje)
            except Exception as e:
                st.error(f"Error al borrar tablas: {e}")
    
    st.markdown("---")
    st.subheader("Información del Esquema")
    
    with st.expander("Ver estructura de tablas"):
        st.code("""
-- MEDICAMENTOS: Catálogo de medicamentos
CREATE TABLE MEDICAMENTOS (
    Codigo_Med VARCHAR2(10) PRIMARY KEY,
    Nombre VARCHAR2(50) NOT NULL,
    Proveedor VARCHAR2(50),
    Coste NUMBER(10, 2),
    Precio NUMBER(10, 2),
    F_Registro DATE DEFAULT SYSDATE
);

-- STOCK: Control de inventario por lotes
CREATE TABLE STOCK (
    Codigo_Med VARCHAR2(10),
    Lote VARCHAR2(20),
    Cantidad NUMBER(10) DEFAULT 0 NOT NULL,
    F_Caducidad DATE NOT NULL,
    PRIMARY KEY (Codigo_Med, Lote),
    FOREIGN KEY (Codigo_Med) REFERENCES MEDICAMENTOS(Codigo_Med),
    CHECK (Cantidad >= 0)
);

-- MOVIMIENTOS: Historial de operaciones
CREATE TABLE MOVIMIENTOS (
    ID_Movimiento NUMBER GENERATED AS IDENTITY,
    Codigo_Med VARCHAR2(10),
    Fecha DATE DEFAULT SYSDATE NOT NULL,
    Tipo VARCHAR2(20) NOT NULL,
    Cantidad NUMBER(10) NOT NULL,
    ID_Admin VARCHAR2(10),
    PRIMARY KEY (ID_Movimiento),
    FOREIGN KEY (Codigo_Med) REFERENCES MEDICAMENTOS(Codigo_Med),
    CHECK (Tipo IN ('Compra', 'Consumo', 'Baja', 'Ajuste'))
);
        """, language="sql")

# ========== TAB 2: REGISTRAR MEDICAMENTO ==========
with tab2:
    st.header("Registrar Nuevo Medicamento")
    st.markdown("Añade un nuevo medicamento al catálogo con su lote inicial")
    
    with st.form("form_registrar_medicamento"):
        st.subheader("Datos del Medicamento")
        
        col1, col2 = st.columns(2)
        with col1:
            codigo = st.text_input("Código Medicamento *", placeholder="MED001", max_chars=10)
            nombre = st.text_input("Nombre *", placeholder="Paracetamol 500mg")
            proveedor = st.text_input("Proveedor", placeholder="Farmacéutica XYZ")
        
        with col2:
            coste = st.number_input("Coste (€)", min_value=0.0, step=0.01, format="%.2f")
            precio = st.number_input("Precio Venta (€)", min_value=0.0, step=0.01, format="%.2f")
        
        st.markdown("---")
        st.subheader("Stock Inicial (Opcional)")
        st.caption("Si no se especifica, el medicamento se registra sin stock inicial")
        
        col3, col4, col5 = st.columns(3)
        with col3:
            lote_inicial = st.text_input("Lote Inicial", placeholder="LOTE2025A", max_chars=20)
        with col4:
            cantidad_inicial = st.number_input("Cantidad Inicial", min_value=0, step=1, value=0)
        with col5:
            f_caducidad = st.date_input("Fecha Caducidad", 
                                        value=datetime.now() + timedelta(days=365),
                                        min_value=datetime.now().date())
        
        submitted = st.form_submit_button("Registrar Medicamento", type="primary", use_container_width=True)
        
        if submitted:
            if not codigo or not nombre:
                st.error("Código y Nombre son obligatorios")
            else:
                # Preparar datos del lote inicial
                lote = lote_inicial if lote_inicial else None
                cant = cantidad_inicial if cantidad_inicial > 0 else None
                fecha_cad = f_caducidad if lote else None
                
                exito, mensaje = registrar_medicamento(
                    cursor, codigo, nombre, proveedor, coste, precio,
                    lote, cant, fecha_cad
                )
                
                if exito:
                    st.success(mensaje)
                else:
                    st.error(mensaje)

# ========== TAB 3: AÑADIR LOTE NUEVO ==========
with tab3:
    st.header("Añadir Nuevo Lote")
    st.markdown("Registra un nuevo lote para un medicamento existente (nueva compra con diferente lote)")
    
    # Obtener lista de medicamentos
    try:
        medicamentos = listar_medicamentos(cursor)
        if medicamentos:
            opciones_meds = {f"{m[0]} - {m[1]}": m[0] for m in medicamentos}
            
            with st.form("form_nuevo_lote"):
                medicamento_sel = st.selectbox(
                    "Seleccionar Medicamento *",
                    options=list(opciones_meds.keys())
                )
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    nuevo_lote = st.text_input("Número de Lote *", placeholder="LOTE2025B", max_chars=20)
                with col2:
                    nueva_cantidad = st.number_input("Cantidad *", min_value=1, step=1, value=100)
                with col3:
                    nueva_f_caducidad = st.date_input(
                        "Fecha de Caducidad *",
                        value=datetime.now() + timedelta(days=365),
                        min_value=datetime.now().date()
                    )
                
                id_admin = st.text_input("ID Administrativo", value="ADMIN", max_chars=10)
                
                submitted_lote = st.form_submit_button("Añadir Lote", type="primary", use_container_width=True)
                
                if submitted_lote:
                    if not nuevo_lote:
                        st.error("Debes especificar el número de lote")
                    else:
                        codigo_sel = opciones_meds[medicamento_sel]
                        exito, mensaje = añadir_lote_nuevo(
                            cursor, codigo_sel, nuevo_lote, nueva_cantidad, 
                            nueva_f_caducidad, id_admin
                        )
                        
                        if exito:
                            st.success(mensaje)
                        else:
                            st.error(mensaje)
        else:
            st.info("No hay medicamentos registrados. Ve a la pestaña 'Registrar Medicamento' primero.")
    except Exception as e:
        st.warning(f"Primero debes crear las tablas en la pestaña 'Gestión DDL'")

# ========== TAB 4: GESTIÓN DE STOCK ==========
with tab4:
    st.header("Gestión de Stock (Movimientos)")
    st.markdown("Actualiza el stock de lotes existentes: consumos, bajas y compras")
    
    try:
        medicamentos = listar_medicamentos(cursor)
        if medicamentos:
            opciones_meds = {f"{m[0]} - {m[1]} (Stock: {m[5]})": m[0] for m in medicamentos}
            
            medicamento_stock = st.selectbox(
                "Seleccionar Medicamento",
                options=list(opciones_meds.keys()),
                key="stock_med_selector"
            )
            
            codigo_stock = opciones_meds[medicamento_stock]
            
            # Mostrar lotes disponibles
            st.subheader("Lotes Disponibles")
            lotes = listar_stock_por_medicamento(cursor, codigo_stock)
            
            if lotes:
                import pandas as pd
                # Convertir a lista de tuplas explícitamente
                lotes_data = [tuple(row) for row in lotes]
                df_lotes = pd.DataFrame(lotes_data, columns=["Lote", "Cantidad", "F_Caducidad"])
                st.dataframe(df_lotes, use_container_width=True)
                
                # Formulario de actualización
                st.markdown("---")
                st.subheader("Realizar Movimiento")
                
                with st.form("form_actualizar_stock"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        lote_seleccionado = st.selectbox("Lote *", options=[l[0] for l in lotes])
                    
                    with col2:
                        tipo_mov = st.selectbox(
                            "Tipo de Movimiento *",
                            options=["Consumo", "Compra", "Baja"],
                            help="Consumo/Baja: restan stock | Compra: añade stock"
                        )
                    
                    with col3:
                        cantidad_mov = st.number_input("Cantidad *", min_value=1, step=1, value=1)
                    
                    id_admin_mov = st.text_input("ID Administrativo", value="ADMIN", max_chars=10)
                    
                    submitted_mov = st.form_submit_button("Ejecutar Movimiento", type="primary", use_container_width=True)
                    
                    if submitted_mov:
                        exito, mensaje = actualizar_stock(
                            cursor, codigo_stock, lote_seleccionado, 
                            cantidad_mov, tipo_mov, id_admin_mov
                        )
                        
                        if exito:
                            st.success(mensaje)
                            st.rerun()
                        else:
                            st.error(mensaje)
            else:
                st.info("Este medicamento no tiene lotes registrados. Usa 'Añadir Lote Nuevo' primero.")
        else:
            st.info("No hay medicamentos registrados.")
    except Exception as e:
        st.warning(f"Error: {e}")

# ========== TAB 5: CONSULTAS Y REPORTES ==========
with tab5:
    st.header("Consultas y Reportes")
    
    # Subtabs para diferentes tipos de consultas
    subtab1, subtab2, subtab3 = st.tabs(["Buscar Medicamento", "Lista Completa", "Próximos a Caducar"])
    
    with subtab1:
        st.subheader("Buscar Medicamento por Código")
        codigo_buscar = st.text_input("Código del medicamento", placeholder="MED001")
        
        if st.button("Buscar", type="primary"):
            if codigo_buscar:
                med = consultar_medicamento(cursor, codigo_buscar)
                if med:
                    st.success(f"Medicamento encontrado: {med[1]}")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Código", med[0])
                        st.metric("Proveedor", med[2] or "N/A")
                        st.metric("Coste", f"{med[3]:.2f} €" if med[3] else "N/A")
                    
                    with col2:
                        st.metric("Nombre", med[1])
                        st.metric("Precio Venta", f"{med[4]:.2f} €" if med[4] else "N/A")
                        st.metric("Stock Total", consultar_stock_total(cursor, codigo_buscar))
                    
                    # Mostrar lotes
                    st.markdown("---")
                    st.subheader("Lotes en Stock")
                    lotes = listar_stock_por_medicamento(cursor, codigo_buscar)
                    if lotes:
                        import pandas as pd
                        lotes_data = [tuple(row) for row in lotes]
                        df = pd.DataFrame(lotes_data, columns=["Lote", "Cantidad", "F_Caducidad"])
                        st.dataframe(df, use_container_width=True)
                    else:
                        st.info("Sin stock")
                    
                    # Mostrar movimientos
                    st.markdown("---")
                    st.subheader("Historial de Movimientos")
                    movs = listar_movimientos(cursor, codigo_buscar, limit=20)
                    if movs:
                        import pandas as pd
                        movs_data = [tuple(row) for row in movs]
                        df_mov = pd.DataFrame(movs_data, columns=["ID", "Código", "Nombre", "Fecha", "Tipo", "Cantidad", "Admin"])
                        st.dataframe(df_mov, use_container_width=True)
                    else:
                        st.info("Sin movimientos registrados")
                else:
                    st.warning(f"No se encontró ningún medicamento con código {codigo_buscar}")
            else:
                st.warning("Debes ingresar un código")
    
    with subtab2:
        st.subheader("Lista Completa de Medicamentos")
        try:
            medicamentos = listar_medicamentos(cursor)
            if medicamentos:
                import pandas as pd
                meds_data = [tuple(row) for row in medicamentos]
                df_meds = pd.DataFrame(meds_data, 
                                      columns=["Código", "Nombre", "Proveedor", "Coste", "Precio", "Stock Total", "F_Registro"])
                st.dataframe(df_meds, use_container_width=True)
                st.caption(f"Total de medicamentos: {len(medicamentos)}")
            else:
                st.info("No hay medicamentos registrados")
        except Exception as e:
            st.error(f"Error: {e}")
    
    with subtab3:
        st.subheader("Medicamentos Próximos a Caducar")
        dias_alerta = st.slider("Días de anticipación", min_value=7, max_value=180, value=30, step=1)
        
        try:
            caducando = listar_medicamentos_por_caducar(cursor, dias_alerta)
            if caducando:
                import pandas as pd
                cad_data = [tuple(row) for row in caducando]
                df_cad = pd.DataFrame(cad_data, 
                                     columns=["Código", "Nombre", "Lote", "Cantidad", "F_Caducidad", "Días Restantes"])
                
                # Aplicar estilo según urgencia
                def highlight_urgencia(row):
                    if row['Días Restantes'] <= 7:
                        return ['background-color: #ffcccc'] * len(row)
                    elif row['Días Restantes'] <= 15:
                        return ['background-color: #fff3cd'] * len(row)
                    else:
                        return [''] * len(row)
                
                st.dataframe(df_cad.style.apply(highlight_urgencia, axis=1), use_container_width=True)
                st.caption("Rojo: <= 7 días | Amarillo: <= 15 días")
            else:
                st.success(f"No hay medicamentos próximos a caducar en los próximos {dias_alerta} días")
        except Exception as e:
            st.error(f"Error: {e}")

# ========== TAB 6: VER TABLAS ==========
with tab6:
    st.header("Visualización de Tablas")
    
    try:
        mostrar_tablas_medicamentos(cursor)
    except Exception as e:
        st.warning(f"Las tablas aún no han sido creadas. Ve a 'Gestión DDL' para crearlas.")

# ========== FOOTER ==========
st.markdown("---")
st.caption("Sistema de Gestión de Medicamentos - Práctica 3 DDSI")
