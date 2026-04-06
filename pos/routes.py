from . import pos
from flask import render_template, request, redirect, url_for, flash, session
from models import db, Producto, Venta, DetalleVenta
from datetime import datetime
from sqlalchemy import text

@pos.route("/pos")
def pos_home():
    productos = Producto.query.filter_by(estado="activo").all()

    if "carrito" not in session:
        session["carrito"] = []

    # 🔔 PEDIDOS EN LÍNEA (estado solicitado)
    pedidos_online = db.session.execute(text("""
        SELECT v.idVenta, 
               GROUP_CONCAT(CONCAT(dv.cantidad, 'x ', p.nombre) SEPARATOR ', ') as detalle
        FROM ventas v
        JOIN detalleVenta dv ON v.idVenta = dv.idVenta
        JOIN productos p ON dv.idProducto = p.idProducto
        WHERE v.estado = 'solicitado'
        GROUP BY v.idVenta
    """)).fetchall()

    return render_template(
        "pos/pos.html",
        productos=productos,
        carrito=session["carrito"],
        pedidos_online=pedidos_online
    )

# 🟢 AGREGAR (Versión unificada que evita el AssertionError)
@pos.route("/pos/agregar", methods=["POST"])
def agregar():
    idProducto = int(request.form.get("idProducto"))
    cantidad = int(request.form.get("cantidad"))
    producto = Producto.query.get(idProducto)

    if not producto:
        flash("Producto no encontrado", "danger")
        return redirect(url_for("pos.pos_home"))

    carrito = session.get("carrito", [])

    # Lógica para sumar cantidad si el producto ya existe en el carrito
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

    session["carrito"] = carrito
    session.modified = True
    return redirect(url_for("pos.pos_home"))

@pos.route("/pos/aceptar/<int:id>")
def aceptar_pedido(id):
    # Al aceptar, el estado cambia a 'pendiente' para que Cocina lo vea
    db.session.execute(text("""
        UPDATE ventas SET estado='pendiente' 
        WHERE idVenta = :id
    """), {"id": id})
    db.session.commit()

    flash(f"Pedido #{id} aceptado y enviado a cocina", "success")
    return redirect(url_for("pos.pos_home"))

@pos.route("/pos/eliminar/<int:index>")
def eliminar(index):
    carrito = session.get("carrito", [])
    if 0 <= index < len(carrito):
        carrito.pop(index)
    session["carrito"] = carrito
    session.modified = True
    return redirect(url_for("pos.pos_home"))

@pos.route("/pos/confirmar")
def confirmar():
    carrito = session.get("carrito", [])
    if not carrito:
        flash("Carrito vacío", "danger")
        return redirect(url_for("pos.pos_home"))

    try:
        # Se registra como 'pendiente' directamente si es venta de mostrador
        nueva_venta = Venta(idEmpleado=2, fecha=datetime.now(), estado='pendiente')
        db.session.add(nueva_venta)
        db.session.flush()

        for item in carrito:
            detalle = DetalleVenta(
                idVenta=nueva_venta.idVenta,
                idProducto=item["id"],
                cantidad=item["cantidad"]
            )
            db.session.add(detalle)
        
        db.session.commit()
        session["carrito"] = []
        flash("Venta de mostrador realizada", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error: {str(e)}", "danger")
    
    return redirect(url_for("pos.pos_home"))