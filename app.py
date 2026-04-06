from flask import Flask, render_template
from flask_wtf.csrf import CSRFProtect
from config import DevelopmentConfig
from flask_migrate import Migrate

from pos import pos
from cocina import cocina
from pedidos import pedidos
from models import db

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

app.register_blueprint(pos)
app.register_blueprint(cocina)
app.register_blueprint(pedidos)

db.init_app(app)
migrate = Migrate(app, db)
csrf = CSRFProtect(app)


@app.route("/")
@app.route("/index")
def index():
    return render_template("index.html")


@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    csrf.init_app(app)
    with app.app_context():
        db.create_all()
    app.run(debug=True)