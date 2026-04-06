from flask import Blueprint

cocina = Blueprint(
    'cocina',
    __name__,
    template_folder='templates',
    static_folder='static'
)

from . import routes