from wtforms import Form
from wtforms import IntegerField, StringField, EmailField, SelectField
from wtforms import validators


class PedidoForm(Form):
    idProducto = SelectField(
        'Producto',
        coerce=int,
        validators=[validators.DataRequired()]
    )

    cantidad = IntegerField(
        'Cantidad',
        [validators.DataRequired()]
    )


class EstadoForm(Form):
    idVenta = IntegerField('idVenta', [
        validators.DataRequired()
    ])

    estado = SelectField(
        'Estado',
        choices=[
            ('pendiente', 'Pendiente'),
            ('preparando', 'Preparando'),
            ('listo', 'Listo')
        ],
        validators=[validators.DataRequired()]
    )