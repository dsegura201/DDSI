import streamlit as st
import pandas as pd

def borrartablas(cursor):
    cursor.execute("DROP TABLE detallepedido;")
    cursor.execute("DROP TABLE stock;")
    cursor.execute("DROP TABLE pedido;")

def aniadirstock(cursor):
    valores = [(1,75),(2,40),(3,70),(4,50),(5,90),(6,3),(7,40),(8,70),(9,50),(10,90)]
    for v in valores:
        cursor.execute("INSERT INTO stock VALUES (?,?)",(v))


def creartablas(cursor):
    create_stock= """CREATE TABLE stock (
    Cproducto INT PRIMARY KEY,
    Cantidad INT);"""

    create_pedido = """CREATE TABLE pedido (
    Cpedido INT PRIMARY KEY,
    Ccliente INT,
    Fechapedido DATE);"""

    create_detalle = """CREATE TABLE detallepedido (
    Cpedido INT,
    Cproducto INT,
    Cantidad INT,
    PRIMARY KEY (Cpedido, Cproducto),
    FOREIGN KEY (Cpedido) REFERENCES pedido(Cpedido),
    FOREIGN KEY (Cproducto) REFERENCES stock(Cproducto)
    );"""

    cursor.execute(create_stock)
    cursor.execute(create_pedido)
    cursor.execute(create_detalle)



def aniadir_pedido(cursor, Cpedido, Ccliente, Fecha):
    cursor.execute(
        "INSERT INTO pedido (Cpedido, Ccliente, Fechapedido) VALUES (?,?,?)",
        (Cpedido, Ccliente, Fecha)
    )

def aniadir_detalle(cursor, Cpedido, Cproducto, Cantidad):
    # Comprobar stock disponible
    cursor.execute("SELECT Cantidad FROM stock WHERE Cproducto = ?", (Cproducto))
    result = cursor.fetchone()
    if not result:
        return False, "Producto no existe"
    stock_disponible = result[0]
    if Cantidad > stock_disponible:
        return False, f"No hay suficiente stock. Disponible: {stock_disponible}"
    
    # Insertar detalle
    cursor.execute(
        "INSERT INTO detallepedido (Cpedido, Cproducto, Cantidad) VALUES (?,?,?)",
        (Cpedido, Cproducto, Cantidad)
    )
    # Actualizar stock
    cursor.execute(
        "UPDATE stock SET Cantidad = Cantidad - ? WHERE Cproducto = ?",
        (Cantidad, Cproducto)
    )
    return True, "Detalle añadido correctamente"

def mostrar_tablas(cursor):
    col1,col2, col3 = st.columns(3)
    with col1:
            st.write("mostrando pedido ")
            cursor.execute("SELECT * FROM pedido")
            rows = cursor.fetchall()
            data = pd.DataFrame(rows)
            st.table(data)
    with col2:
            st.write("mostrando detallepedido ")
            cursor.execute("SELECT * FROM detallepedido")
            rows = cursor.fetchall()
            data = pd.DataFrame(rows)
            st.table(data)
    with col3:    
            st.write("mostrando stock")
            cursor.execute("SELECT * FROM stock")
            rows = cursor.fetchall()
            data = pd.DataFrame(rows)
            st.table(data)
    

## falta por hacer 
def eliminar_pedido(cursor, Cpedido):
    cursor.execute("ROLLBACK to s1")
    ## ? hacemos rollback o delete/??
    cursor.execute("DELETE FROM pedido WHERE Cpedido = ?", (Cpedido,))
