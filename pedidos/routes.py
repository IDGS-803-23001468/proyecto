from . import pedidos
from flask import render_template, request, redirect, url_for, flash, session
from models import db, Producto, Venta, DetalleVenta
from datetime import datetime

@pedidos.route("/pedidos")
def pedidos_home():
    productos = Producto.query.filter_by(estado="activo").all()
    return render_template("pedidos/pedidos.html", productos=productos)


@pedidos.route("/pedidos/agregar", methods=["POST"])
def agregar_pedido():
    idProducto = int(request.form.get("idProducto"))
    cantidad = int(request.form.get("cantidad", 1))
    producto = Producto.query.get(idProducto)

    if "carrito_digital" not in session:
        session["carrito_digital"] = []

    carrito = session["carrito_digital"]

    encontrado = False
    for item in carrito:
        if item["id"] == idProducto:
            item["cantidad"] += cantidad
            encontrado = True
            break

    if not encontrado:
        carrito.append({
            "id": producto.idProducto,
            "nombre": producto.nombre,
            "precio": producto.precio,
            "cantidad": cantidad
        })

    session["carrito_digital"] = carrito
    session.modified = True

    flash(f"{producto.nombre} agregado", "success")
    return redirect(url_for("pedidos.pedidos_home"))


# 🟢 ESTA ES LA FUNCIÓN QUE TE FALTABA PARA EL BOTÓN "Limpiar carrito"
@pedidos.route("/pedidos/limpiar")
def limpiar_carrito():
    session["carrito_digital"] = []
    session.modified = True
    flash("Carrito vaciado", "info")
    return redirect(url_for("pedidos.pedidos_home"))


@pedidos.route("/confirmar_orden")
def confirmar_pedido():
    carrito = session.get("carrito_digital", [])

    if not carrito:
        flash("Carrito vacío", "danger")
        return redirect(url_for("pedidos.pedidos_home"))

    try:
        nueva = Venta(
            idEmpleado=2,
            fecha=datetime.now(),
            estado="solicitado"  # 🔥 Llega al cajero como notificación
        )
        db.session.add(nueva)
        db.session.commit()

        for item in carrito:
            detalle = DetalleVenta(
                idVenta=nueva.idVenta,
                idProducto=item["id"],
                cantidad=item["cantidad"]
            )
            db.session.add(detalle)

        db.session.commit()
        session["carrito_digital"] = []

        flash("Pedido enviado a caja 🔔", "success")

    except Exception as e:
        db.session.rollback()
        flash(str(e), "danger")

    return redirect(url_for("pedidos.pedidos_home"))


@pedidos.route("/pedidos/eliminar/<int:index>")
def eliminar_del_carrito(index):
    carrito = session.get("carrito_digital", [])
    if 0 <= index < len(carrito):
        carrito.pop(index)
    session["carrito_digital"] = carrito
    session.modified = True
    return redirect(url_for("pedidos.pedidos_home"))