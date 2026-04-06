from . import cocina
from flask import render_template, request, redirect, url_for, flash
from models import db
from sqlalchemy import text

@cocina.route("/cocina")
def cocina_home():
    query = text("""
        SELECT v.idVenta, v.fecha, v.estado,
               GROUP_CONCAT(CONCAT(dv.cantidad, 'x ', p.nombre) SEPARATOR ', ') as detalle
        FROM ventas v
        JOIN detalleVenta dv ON v.idVenta = dv.idVenta
        JOIN productos p ON dv.idProducto = p.idProducto
        WHERE v.estado IN ('pendiente', 'preparando')
        GROUP BY v.idVenta
        ORDER BY v.fecha ASC
    """)
    
    pedidos = db.session.execute(query).fetchall()
    return render_template("cocina/cocina.html", pedidos=pedidos)


@cocina.route("/cocina/estado/<int:id>/<estado>")
def cambiar_estado(id, estado):
    try:
        if estado == "listo":
            # 1. Primero obtenemos los productos que tiene esa venta para poder procesarlos
            # Consultamos el detalle de la venta que el cajero mandó
            detalles = db.session.execute(text("""
                SELECT idProducto, cantidad 
                FROM detalleVenta 
                WHERE idVenta = :id
            """), {"id": id}).fetchall()

            # 2. Por cada producto en la orden, llamamos al procedimiento de tus compañeros
            for d in detalles:
                # El procedimiento realizar_venta(idEmpleado, idProducto, cantidad)
                # Ya descuenta insumos, revisa stock y registra la venta internamente
                db.session.execute(
                    text("CALL realizar_venta(:idEmp, :idProd, :cant)"),
                    {"idEmp": 3, "idProd": d[0], "cant": d[1]} 
                )

            # 3. Finalmente, como el SP de tus compañeros crea una NUEVA venta, 
            # simplemente marcamos la orden original como 'listo' para que desaparezca
            db.session.execute(
                text("UPDATE ventas SET estado='listo' WHERE idVenta = :id"),
                {"id": id}
            )

            db.session.commit()
            flash(f"Orden #{id} completada: Insumos descontados por STP ✅", "success")

        elif estado == "preparando":
            db.session.execute(
                text("UPDATE ventas SET estado='preparando' WHERE idVenta = :id"),
                {"id": id}
            )
            db.session.commit()
            flash(f"Orden #{id} en preparación", "info")

    except Exception as e:
        db.session.rollback()
        flash(f"Error al procesar con STP: {str(e)}", "danger")

    return redirect(url_for("cocina.cocina_home"))