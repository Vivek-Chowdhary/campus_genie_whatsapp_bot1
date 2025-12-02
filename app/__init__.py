from flask import Flask
from .whatsapp_app import whatsapp_bp
from .database import init_db

def create_app():
    app = Flask(__name__)

    # Database initialize karega (tables + demo data)
    init_db()

    @app.route("/")
    def home():
        return "Campus Genie WhatsApp Bot – Backend is running ✅"

    # WhatsApp routes
    app.register_blueprint(whatsapp_bp)  # /whatsapp route enabled

    return app
