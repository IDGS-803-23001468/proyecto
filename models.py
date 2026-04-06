from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Producto(db.Model):
    __tablename__ = 'productos'

    idProducto = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100))
    descripcion = db.Column(db.String(255))
    precio = db.Column(db.Float)
    estado = db.Column(db.String(20))


class Venta(db.Model):
    __tablename__ = 'ventas'

    idVenta = db.Column(db.Integer, primary_key=True)
    idEmpleado = db.Column(db.Integer)
    fecha = db.Column(db.DateTime)
    estado = db.Column(db.String(50))


class DetalleVenta(db.Model):
    __tablename__ = 'detalleVenta'

    idDetalle = db.Column(db.Integer, primary_key=True)
    idVenta = db.Column(db.Integer)
    idProducto = db.Column(db.Integer)
    cantidad = db.Column(db.Integer)