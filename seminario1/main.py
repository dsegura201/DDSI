import streamlit as st
import functions as fn
import pyodbc
import pandas as pd
import datetime

if "initialized" not in st.session_state:
    st.session_state.initialized = True
    print("conectandose a bd")
    #se ejecuta al iniciar
    st.write("Inicializando...")
    
    # string para conectarse a la base de datos 
    # driver = pyodbc.drivers()[0]

    # En el caso de tener varios drivers instalados, utilizamos la siguiente línea para escoger el correcto
    driver = [d for d in pyodbc.drivers() if "Oracle" in d][0]

    print(driver)
    hostname = 'oracle0.ugr.es'
    puerto = '1521'
    servicio = 'practbd'
    usuario = 'x5571079'
    contrasenia = 'x5571079'

    connstr = (
        f'DRIVER={{{driver}}};'
            f'DBQ=//{hostname}:{puerto}/{servicio};'
        f'UID={usuario};'
        f'PWD={contrasenia};'
    )
    try :
        connection = pyodbc.connect(connstr)
        print(f'Conexion hecha con usuario : ${usuario}')
    except pyodbc.Error as ex:
        print('Conexion fallida' ,ex)
    st.session_state.connection=connection
    st.session_state.cursor = connection.cursor()


cursor = st.session_state.cursor
connection = st.session_state.connection


# Inicializar estado
if 'page' not in st.session_state:
    st.session_state.page = 'principal'


# menu principal 

if st.session_state.page == 'principal':
    st.title("Menú Principal")
    col1 , col2, col3 = st.columns(3)
    with col1:
        if st.button("Borrar tablas"):
            fn.borrartablas(cursor)
            st.write("Tablas borradas")
    with col2:
        if st.button("Crear tablas"):
            fn.creartablas(cursor)
            st.write("Tablas creadas")
    with col3:
        if st.button("Aniadir stock"):
            fn.aniadirstock(cursor)
            st.write("Stock añadido") 
            cursor.commit()
            
    
    if st.button("Mostrar Tablas"):
        fn.mostrar_tablas(cursor)


    st.subheader("Dar de alta nuevo pedido")
    with st.form("Alta nuevo pedido"):
        cpedido = st.number_input("Cpedido",value=None)
        ccliente = st.number_input("Ccliente",value=None)
        fecha= st.date_input("Fecha", value=None)

        submit = st.form_submit_button("Crear (doble click para continuar)")
        if submit:
            cursor.execute("SAVEPOINT s1")
            fn.aniadir_pedido(cursor,cpedido,ccliente,fecha)
            cursor.execute("SAVEPOINT s2")
            print(cpedido,ccliente,type(fecha))
            st.write("detalle pedido creado")
            st.session_state.page = 'secundario'

    if st.button("Desconectar"):
        cursor.commit()
        cursor.close()
        connection.close()

#menu secundario 
elif st.session_state.page == 'secundario':
    st.title("Menú Secundario")
    st.write("Estás en el menú secundario.")

    # Control para abrir formulario, de esta forma en un inicio estará oculto hasta que se presione el botón
    # y no se ejecutará un segundo rerun que haga que no se guarden los valores dentro de la tabla
    if "mostrar_form_detalle" not in st.session_state:
        st.session_state.mostrar_form_detalle = False

    # Botón que muestra/oculta el formulario
    if st.button("Añadir detalles al pedido"):
        st.session_state.mostrar_form_detalle = True

    # Si el formulario está activo
    if st.session_state.mostrar_form_detalle:
        with st.form("Añadir detalle a pedido"):
            cpedido_d = st.number_input("Cpedido detalle", value=None)
            cproducto_d = st.number_input("Cproducto detalle", value=None)
            cantidad_d = st.number_input("Cantidad detalle", value=None)

            submit_d = st.form_submit_button("Añadir detalle (doble click para continuar)")

            if submit_d:
                fn.aniadir_detalle(cursor, cpedido_d, cproducto_d, cantidad_d)
                st.success("Detalles añadidos al pedido")
                fn.mostrar_tablas(cursor)
                # ocultar el formulario tras enviar
                st.session_state.mostrar_form_detalle = False

    ## opcion 2 ### hacer el rollback 
    if st.button("Eliminar detalles pedido"):
        st.write("eliminar pedido")
        cursor.execute("ROLLBACK to s2") 
        fn.mostrar_tablas(cursor)
    
    ## opcion3 
    if st.button("Elimina detalle y pedido (doble click para continuar)"):
        st.write("elimina detalle y pedido")
        st.session_state.page = 'principal'
        cursor.execute("ROLLBACK to s1")
        fn.mostrar_tablas(cursor)
    
    # Botón para volver
    if st.button("Guardar cambios (doble click para continuar)"):
        cursor.commit()
        st.session_state.page = 'principal'
    
    

