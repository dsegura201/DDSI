import streamlit as st
import functions as fn
import pandas as pd
cursor = st.session_state.cursor
st.set_page_config(page_title="Gestion de facturacion")
st.sidebar.header("Gestion de facturacion")
crear,modificar,consultar,seguro,pago = st.tabs([
    "Crear Factura",
    "Modificar Factura",
    "Consultar Historial ",
    "Consultar Seguro",
    "Registrar Pago",
])
with crear:
    with st.expander("🛠️ Opciones de Administrador (Borrar/Crear Tablas)"):
        col1, col2 ,col3= st.columns(3)
        with col1:
            if st.button("Borrar Tablas"):
                fn.borrartablasfactura(cursor)
                st.warning("Tablas borradas.")
        with col2:
            if st.button("Crear Tablas"):
                fn.creartablasfacturas(cursor)
                st.success("Tablas creadas.")
        with col3:
            if st.button("Rellenar seguro"):
                fn.rellenarseguro(cursor)
                st.success("seguro rellenado")
     

    # 1. AVISO LEGAL Y CONSENTIMIENTO
    st.markdown("### 🔒 Protección de Datos y Privacidad")
    st.info("""
    **AVISO LEGAL OBLIGATORIO:**
    De conformidad con la normativa vigente de Protección de Datos (RGPD y LOPD-GDD):
    * **Responsable:** Gestión de facturación.
    * **Finalidad:** Gestión de facturación de los pacientes  y pagos de la plataforma.
    * **Derechos:** Puede ejercer sus derechos de acceso, rectificación y supresión.
    * **Plazo de conservación** Indefinido hasta su respectivo bloqueo.
    
    Para proceder al registro, debe aceptar explícitamente el tratamiento de estos datos.
    """)
    
    # Checkbox que actúa como llave
    acepta_rgpd = st.checkbox("✅ He leído y acepto la Política de Privacidad y el tratamiento de mis datos.")
    
    st.markdown("---")

    # 2. LÓGICA CONDICIONAL: Si no acepta, no ve el formulario
    if acepta_rgpd:
        st.success("Consentimiento verificado. Formulario habilitado.")

        with st.form(key="Crear factura"):
            errores = False
            nss=st.text_input("Numero de seguridad social",max_chars=12)
            precio = st.number_input("Precio total", value=0.0, step=0.01, format="%.2f")
            porcentaje = st.number_input("Porcentaje", value=0.0, step=0.01, format="%.2f")
            recursos=st.text_input("Recursos utilizados")
            
            if st.form_submit_button(key="Crear"):
                if len(nss)!=12 or not nss.isdigit():
                    st.error("El nss debe tener 12 caracteres y todos ellos enteros")
                    errores =True
                if precio <= 0:
                    st.error("El precio debe ser un número mayor que cero ")
                    errores =True
                if porcentaje <0 or porcentaje > 1:
                        errores =True
                        st.error("El porcentaje debe ser un numero entre 0 y 1")
                if len(recursos)>=300:
                        errores =True
                        st.error("La descripcion debe tener 200 caracteres como maximo")
                if not errores:
                    creacion = fn.crearfactura(cursor,nss,precio,porcentaje,recursos)
                    if creacion[1]=="":
                        st.success("Factura creada con exito")
                    if creacion[1]=="nexiste":
                        st.error("No existe un paciente con esos datos")
                    if creacion[1] == "pagar":
                        st.error("El paciente tiene muchas facturas sin pagar")
with modificar:
    st.header("Modificar Factura")

    with st.form(key="Modificar factura"):
        errores = False
        idfactura=st.text_input("ID factura")
        telefono = st.text_input("Telefono",value=None,max_chars=15)
        precio = st.number_input("Precio total", value=None, step=0.01, format="%.2f")
        porcentaje = st.number_input("Porcentaje", value=None, step=0.01, format="%.2f")
        recursos=st.text_input("Recursos utilizados",value=None)
        datos ={}
        
        if st.form_submit_button(key="Modificar"):
            if len(idfactura)<=0 or not idfactura.isdigit():
                errores =True
                st.error("El id de la  factura debe ser un entero positivo")
            if telefono is not None:
                if len(telefono)<=0 or not telefono.isdigit():
                    errores =True
                    st.error("El telefono debe ser un numero de maximo 15 caracteres")
                else:
                    datos["telefono"]=telefono
            if precio is not None:
                if precio < 0:
                    errores =True
                    st.error("El precio debe ser un número mayor que cero ")
                else:
                    datos["precio"]=precio
            if porcentaje is not None:
                if porcentaje <0 or porcentaje > 1:
                    errores =True
                    st.error("El porcentaje debe ser un numero entre 0 y 1")
                else:
                    datos["porcentaje"]=porcentaje
            if recursos is not None:
                if len(recursos)>=300:
                    errores =True
                    st.error("La descripcion debe tener 300 caracteres como maximo")
                else:
                    datos["recursos"]=recursos
            if not errores:

                resultado =fn.modificarfactura(cursor,datos,idfactura)
                if resultado:
                    st.success("Factura modificada con exito")
                else:
                    st.error("ID Factura no existe")


with seguro:
    st.header("Consultar seguro")
    st.header("Buscar por NSS")
    nss = st.text_input("NSS asegurado",max_chars=12)
    if not (len(nss) == 12 and nss.isdigit()):
        st.error("El NSS debe ser una cadena de 12 caracteres")
    else:
        cursor.execute(f"""SELECT * FROM SEGURO WHERE nss = ?""",(nss,))
        rows = cursor.fetchall()
        columnas = [column[0] for column in cursor.description]
        df = pd.DataFrame.from_records(rows, columns=columnas)
        st.dataframe(data=df)
with pago:
    st.header("Registrar pago")
    with st.form(key="Registrar pago"):
        errores = False
        dni=st.text_input("DNI Pagador",max_chars=9)
        idfactura = st.text_input("Id factura")
        nombre =st.text_input("Nombre Pagador",max_chars=50)
        apellidos=st.text_input("Apellidos pagador",max_chars=50)
        tarjeta=st.text_input("Numero de tarjeta",max_chars=15)
        
        if st.form_submit_button(key="Pago"):

            if len(dni) != 9 or not dni[0:-1].isdigit() or not dni[-1].isalpha():
                st.error("El DNI es incorrecto")
                errores =True
            if not idfactura.isdigit():
                st.error("El id de factura debe ser un entero")
                errores =True 
            if not nombre.replace(" ","").isalpha():
                st.error("El nombre debe ser una cadena de caracteres")
                errores =True
            if not apellidos.replace(" ","").isalpha():
                st.error("El apellido debe ser una cadena de caracteres")
                errores =True
            if not tarjeta.isdigit():
                st.error("la tarjeta debe ser un entero")
                errores =True
           
            if not errores:
                getsql = "SELECT idfactura ,nss, dnipagador FROM factura WHERE idfactura = ?"
                cursor.execute(getsql, (idfactura,))
                fila1 = cursor.fetchone()

                getsql = "SELECT * FROM pagador WHERE dni = ?"
                cursor.execute(getsql, (dni,))
                fila2 = cursor.fetchone()
                if not fila1:
                    st.error("la factura no existe")
                else:
                    if not fila1[2]:
                        if not fila2:
                            salida = fn.registrarpagador(cursor,dni,nombre,apellidos,tarjeta,idfactura)
                        else:
                            salida = fn.registrapago(cursor,dni,idfactura)
                            
                        st.success("Pago registrado con exito")

                    else:
                        st.error(f"La factura ya ha sido pagada por {fila1[2]}")




with consultar:
    st.header("Consultar Historial de facturas")
    with st.form(key="historial"):
        nss = st.text_input("NSS",value=None,max_chars=12)
        if nss is not None:
            if len(nss)!=12 or not nss.isdigit():
                st.error("El nss debe tener 12 caracteres y todos ellos enteros")
                nss=None
        if st.form_submit_button("Buscar"):
            st.write("Buscando por nss")

    pagadas ,nopagadas = st.columns(2)

    with pagadas:
        st.header("Facturas pagadas")
        if nss:
            cursor.execute("""SELECT F.*, P.nombre AS npagador, P.apellido AS apagdor, P.tarjeta FROM FACTURA F JOIN PAGADOR P ON F.dnipagador = P.dni
            WHERE F.dnipagador IS NOT NULL 
            AND F.nss = ?;""",(nss,))
        else:
            cursor.execute("""SELECT F.*, P.nombre AS npagador, P.apellido AS apagdor, P.tarjeta FROM FACTURA F JOIN PAGADOR P ON F.dnipagador = P.dni
            WHERE F.dnipagador IS NOT NULL ;""")

        rows = cursor.fetchall()
        columnas = [column[0] for column in cursor.description]
        df = pd.DataFrame.from_records(rows, columns=columnas)
        st.dataframe(data=df)
    with nopagadas:
        st.header("Facturas no pagadas")
        if nss:
            cursor.execute("""SELECT * FROM FACTURA WHERE dnipagador IS  NULL AND nss = ?;""",(nss,))
        else:
            cursor.execute("""SELECT * FROM FACTURA WHERE dnipagador IS NULL;""")

        rows = cursor.fetchall()
        columnas = [column[0] for column in cursor.description]
        df = pd.DataFrame.from_records(rows, columns=columnas)
        st.dataframe(data=df)

