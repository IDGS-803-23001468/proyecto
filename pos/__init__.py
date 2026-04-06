from flask import Blueprint

pos = Blueprint(
    'pos',
    __name__,
    template_folder='templates',
    static_folder='static'
)

from . import routes