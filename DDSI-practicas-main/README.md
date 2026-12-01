<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Oracle-F80000?style=for-the-badge&logo=oracle&logoColor=white" alt="Oracle">
  <img src="https://img.shields.io/badge/UGR-Inform%C3%A1tica%20y%20Mates-b91c1c?style=for-the-badge" alt="UGR">
</p>

<h1 align="center">🏥 DDSI · Sistema de Información Hospitalario</h1>

<p align="center">
  Prácticas de Diseño y Desarrollo de Sistemas de Información (DDSI) del Doble Grado en Informática y Matemáticas, Universidad de Granada.<br>
  Aplicación web para gestionar un <b>hospital privado</b>, hecha en equipo con <b>Python</b>, <b>Streamlit</b> y una base de datos <b>Oracle</b>.
</p>

---

## 👥 Proyecto en equipo

La práctica se ha desarrollado entre **6 personas**, cada una responsable de un subsistema. Mi parte es la **gestión de citas y agenda médica**.

| Subsistema | Descripción | |
|---|---|:-:|
| 🧑‍⚕️ Pacientes | Alta de pacientes, ficha médica, ingresos y altas hospitalarias | |
| 📅 **Citas y agenda médica** | Solicitar, cancelar y reprogramar citas, y consultar la agenda de cada médico | ⭐ **Mi parte** |
| 👩‍💼 Personal | Altas y bajas de personal, incidencias y horarios | |
| 💊 Recursos hospitalarios | Medicamentos, lotes, stock y caducidades | |
| 💶 Facturación y seguros | Facturas, seguros y pagos | |
| 🍽️ Catering | Dietas, entregas e incidencias de platos | |

---

## ⭐ Mi parte: gestión de citas y agenda médica

Código en [`p3/pages/Gestion_de_citas.py`](./p3/pages/Gestion_de_citas.py) y en las funciones de citas de [`p3/functions.py`](./p3/functions.py).

| Operación | Qué hace |
|---|---|
| 📝 **Solicitar cita** | Registra una cita para un paciente en una especialidad, con un médico y una fecha y hora |
| ❌ **Cancelar cita** | Cancela una cita activa indicando el motivo |
| 🔁 **Reprogramar cita** | Cambia la fecha y hora de una cita |
| 📋 **Citas de un paciente** | Lista las citas de un paciente por su número de Seguridad Social |
| 🗓️ **Agenda de un médico** | Consulta las citas de un médico en un rango de fechas |

Cada cita tiene un identificador único, un médico asignado y un estado (*Activa*, *Cancelada* o *Realizada*). Un paciente no puede tener dos citas activas en la misma especialidad.

---

## 🗂️ Estructura

```text
├── seminario1/   # Seminario 1: conexión a Oracle desde Python con Streamlit (stock y pedidos)
└── p3/           # Práctica 3: aplicación del hospital
    ├── Main.py          # portada y comprobación de la conexión
    ├── functions.py     # acceso a la base de datos (DDL y DML de todos los subsistemas)
    ├── pages/           # una página de Streamlit por subsistema
    └── requirements.txt
```

---

## 🚀 Cómo ejecutarlo

Necesitas Python 3, el **driver ODBC de Oracle** (Instant Client) y acceso a la base de datos Oracle de la UGR (desde fuera, con la **VPN de la UGR**).

```bash
cd p3
python3 -m venv venv
source venv/bin/activate          # en Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run Main.py
```

> 🔐 La conexión se configura con tu usuario y contraseña de Oracle en `functions.py`. **No subas tus credenciales al repositorio.**

---

<p align="center">
  <b>David Segura Sánchez</b> · <a href="https://github.com/dsegura201">@dsegura201</a>
</p>
