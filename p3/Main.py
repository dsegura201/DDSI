import streamlit as st
import functions as fn

# 1. CONFIGURACIÓN DE PÁGINA
st.set_page_config(
    page_title="Sistema Hospitalario",
    page_icon="🏥",
    layout="wide"
)

# 2. INTENTAR CONECTAR
# Si la conexión falla, mostramos error y PARAMOS la ejecución (st.stop)
# para que no intente leer el cursor más abajo y falle.
if fn.inicializar_conexion():
    st.sidebar.success("✅ Conectado a Oracle UGR")
else:
    st.sidebar.error("❌ Error de conexión")
    st.error("No se pudo conectar a la base de datos. Revise usuario/contraseña en functions.py")
    st.stop() # <--- ESTO ES LO QUE ARREGLA TU ERROR

# 3. RECUPERAR CURSOR (Solo llegamos aquí si la conexión fue exitosa)
#cursor = st.session_state.cursor

# ==============================================================================
# CONTENIDO DE LA PORTADA
# ==============================================================================

st.title("🏥 Sistema de Gestión Hospitalaria")

st.markdown("""
### Bienvenido al Sistema Integral
Seleccione un subsistema en el menú de la izquierda para comenzar a trabajar.

**Módulos disponibles:**
- **Pacientes:** Gestion de pacientes
""")

# Opcional: Mostrar estado de tablas en la portada si quieres
with st.expander("Verificar estado del sistema"):
    st.write("Si ves las tablas abajo, la conexión funciona correctamente:")
    try:
        a=1
        fn.mostrar_tablas(st.session_state.cursor)
    except Exception as e:
        st.error(f"Error al leer tablas: {e}")

st.info("👈 Usa el menú lateral para navegar al módulo de Pacientes.")
