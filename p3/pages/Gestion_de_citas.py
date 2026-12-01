import streamlit as st
import pandas as pd
from datetime import datetime, time
import sys, os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from functions import *

st.set_page_config(
    page_title="Gestión de Citas",
    page_icon="📅",
    layout="wide"
)

st.title("📅 Gestión de Citas y Agenda Médica")
st.markdown("---")

# ---------------------------------------------------------
# CHECKS AUXILIARES
# ---------------------------------------------------------
def check_nss(nss: str) -> bool:
    return bool(nss) and len(nss) == 12 and nss.isdigit()

def check_id6(x: str) -> bool:
    return bool(x) and len(x) == 6

def show_input_error(msg: str):
    st.error(f"❌ {msg}")

# ---------------------------------------------------------
# CONEXIÓN
# ---------------------------------------------------------
if not inicializar_conexion():
    st.stop()

cursor = st.session_state.cursor

# ---------------------------------------------------------
# AVISO LEGAL + CONSENTIMIENTO (RGPD)
# ---------------------------------------------------------
st.markdown("### 🔒 Protección de Datos y Privacidad")
st.info("""
**AVISO LEGAL OBLIGATORIO:**
De conformidad con la normativa vigente de Protección de Datos (RGPD y LOPD-GDD):
* **Responsable:** Gestión RRHH S.L.
* **Finalidad:** Gestión de citas médicas y administración sanitaria.
* **Derechos:** Puede ejercer sus derechos de acceso, rectificación y supresión.

Para proceder, debe aceptar explícitamente el tratamiento de estos datos.
""")

acepta_rgpd = st.checkbox("✅ He leído y acepto la Política de Privacidad y el tratamiento de mis datos.")
st.markdown("---")

# ---------------------------------------------------------
# DDL
# ---------------------------------------------------------
with st.expander("⚙️ Gestión de Base de Datos (Citas)"):
    col1, col2 = st.columns(2)

    with col1:
        if st.button("Crear tablas / vista / trigger"):
            ok, msg = crear_tablas_citas(cursor)
            if ok:
                st.success(msg)
            else:
                st.error(msg)

    with col2:
        if st.button("Borrar tablas de citas"):
            ok, msg = borrar_tablas_citas(cursor)
            if ok:
                st.warning(msg)
            else:
                st.error(msg)

# ---------------------------------------------------------
# SI NO ACEPTA RGPD, BLOQUEAMOS LOS FORMULARIOS
# ---------------------------------------------------------
if not acepta_rgpd:
    st.warning("Debes aceptar el aviso legal para habilitar la gestión de citas.")
    st.stop()

st.success("Consentimiento verificado. Formularios habilitados.")
st.markdown("---")

# ---------------------------------------------------------
# TABS
# ---------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "RF2.1 Solicitar cita",
    "RF2.2 Cancelar cita",
    "RF2.3 Reprogramar cita",
    "RF2.4 Citas del paciente",
    "RF2.5 Agenda del médico"
])

# =========================================================
# RF2.1 – Solicitar cita
# =========================================================
with tab1:
    st.subheader("Solicitar cita médica")

    with st.form("rf21"):
        nss = st.text_input("NSS del paciente (12 dígitos)", max_chars=12, key="rf21_nss")
        especialidad = st.text_input("Especialidad (máx 20)", max_chars=20, key="rf21_especialidad")

        col1, col2 = st.columns(2)
        with col1:
            fecha = st.date_input("Fecha de la cita", key="rf21_fecha")
        with col2:
            hora = st.time_input("Hora de la cita", value=time(10, 0), key="rf21_hora")

        # médico por defecto, no me voy a complicar más
        idmedico = "M00001"

        submit = st.form_submit_button("Solicitar cita")

        if submit:
            if not check_nss(nss):
                show_input_error("NSS inválido (debe tener 12 dígitos numéricos).")
                st.stop()

            if not especialidad or len(especialidad) > 20:
                show_input_error("Especialidad obligatoria (máx 20 caracteres).")
                st.stop()

            fechahora = datetime.combine(fecha, hora)
            if fechahora <= datetime.now():
                show_input_error("La fecha/hora debe ser posterior al momento actual.")
                st.stop()

            ok, msg = solicitar_cita(cursor, nss, especialidad, fechahora, idmedico=idmedico)
            if ok:
                st.success(msg)
            else:
                st.error(msg)

# =========================================================
# RF2.2 – Cancelar cita
# =========================================================
with tab2:
    st.subheader("Cancelar cita médica")

    with st.form("rf22"):
        nss = st.text_input("NSS (12 dígitos)", max_chars=12, key="rf22_nss")
        idcita = st.text_input("IdCita (6)", max_chars=6, key="rf22_idcita")
        motivo = st.text_input("MotivoCancelacion (máx 20)", max_chars=20, key="rf22_motivo")

        submit = st.form_submit_button("Cancelar")

        if submit:
            if not check_nss(nss):
                show_input_error("NSS inválido (12 dígitos).")
                st.stop()

            if not check_id6(idcita):
                show_input_error("IdCita inválido (debe tener 6 caracteres).")
                st.stop()

            if not motivo or len(motivo) > 20:
                show_input_error("MotivoCancelacion obligatorio (máx 20 caracteres).")
                st.stop()

            ok, msg = cancelar_cita(cursor, nss, idcita, motivo)
            if ok:
                st.success(msg)
            else:
                st.error(msg)

# =========================================================
# RF2.3 – Reprogramar cita
# =========================================================
with tab3:
    st.subheader("Reprogramar cita")

    with st.form("rf23"):
        nss = st.text_input("NSS (12 dígitos)", max_chars=12, key="rf23_nss")
        idcita = st.text_input("IdCita (6)", max_chars=6, key="rf23_idcita")

        col1, col2 = st.columns(2)
        with col1:
            fecha = st.date_input("Nueva fecha", key="rf23_fecha")
        with col2:
            hora = st.time_input("Nueva hora", value=time(10, 0), key="rf23_hora")

        submit = st.form_submit_button("Reprogramar")

        if submit:
            if not check_nss(nss):
                show_input_error("NSS inválido (12 dígitos).")
                st.stop()

            if not check_id6(idcita):
                show_input_error("IdCita inválido (6 caracteres).")
                st.stop()

            nueva_fh = datetime.combine(fecha, hora)
            if nueva_fh <= datetime.now():
                show_input_error("La nueva fecha/hora debe ser posterior a ahora.")
                st.stop()

            ok, msg = reprogramar_cita(cursor, nss, idcita, nueva_fh)
            if ok:
                st.success(msg)
            else:
                st.error(msg)

# =========================================================
# RF2.4 – Citas del paciente
# =========================================================
with tab4:
    st.subheader("Citas del paciente")

    nss = st.text_input("NSS del paciente (12 dígitos)", max_chars=12, key="rf24_nss")

    if st.button("Consultar citas", key="rf24_btn"):
        if not check_nss(nss):
            show_input_error("NSS inválido (12 dígitos).")
            st.stop()

        filas = listar_citas_paciente(cursor, nss)

        if filas:
            filas = [tuple(f) for f in filas]
            df = pd.DataFrame(
                filas,
                columns=["IdCita", "IdMedico", "Especialidad", "FechaHora", "Estado", "MotivoCancelacion"]
            )
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No hay citas para ese NSS.")

# =========================================================
# RF2.5 – Agenda del médico
# =========================================================
with tab5:
    st.subheader("Agenda del médico")

    idmedico = st.text_input("Id del médico (6)", max_chars=6, value="M00001", key="rf25_idmedico")

    col1, col2 = st.columns(2)
    with col1:
        fecha_ini = st.date_input("Fecha inicio", key="rf25_ini")
    with col2:
        fecha_fin = st.date_input("Fecha fin", key="rf25_fin")

    if st.button("Consultar agenda", key="rf25_btn"):
        if not check_id6(idmedico):
            show_input_error("IdMedico inválido (6 caracteres).")
            st.stop()

        if fecha_fin < fecha_ini:
            show_input_error("La fecha fin no puede ser anterior a la fecha inicio.")
            st.stop()

        dt_ini = datetime.combine(fecha_ini, time(0, 0))
        dt_fin = datetime.combine(fecha_fin, time(23, 59))

        filas = consultar_agenda_medico(cursor, idmedico, dt_ini, dt_fin)

        if filas:
            filas = [tuple(f) for f in filas]
            df = pd.DataFrame(
                filas,
                columns=["IdCita", "IdMedico", "NSS", "Paciente", "Especialidad", "FechaHora", "Estado"]
            )
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("Sin citas en ese rango.")
