from flask import Flask, redirect, url_for
from config import Config
from routes.blocos import blocos_bp
from routes.unidades import unidades_bp
from routes.proprietarios import proprietarios_bp

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY

app.register_blueprint(blocos_bp)
app.register_blueprint(unidades_bp)
app.register_blueprint(proprietarios_bp)


@app.route('/')
def home():
    return redirect(url_for('blocos.index'))


if __name__ == '__main__':
    app.run(debug=Config.DEBUG)
