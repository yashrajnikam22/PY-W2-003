import os
from flask import Flask
from dotenv import load_dotenv
from app.api.routes import api
from app.api.services import create_services
from app.api.auth_service import AuthService
from app.api.error_handlers import register_error_handlers
from database.repositories.auth_repository import AuthRepository

def create_app():

    load_dotenv()

    app = Flask(__name__)

    secret_key = os.getenv("API_SECRET_KEY")

    if not secret_key:
        raise ValueError(
            "API_SECRET_KEY is missing from your .env file."
        )

    app.config["SECRET_KEY"] = secret_key

    app.config["SERVICES"] = create_services()

    app.config["AUTH_SERVICE"] = AuthService(
        AuthRepository(),
        secret_key
    )

    app.register_blueprint(api)

    register_error_handlers(app)

    @app.route("/")
    def home():

        return {
            "status": "success",
            "message": "Welcome to Intelligent Financial System API",
            "version": "1.0",
            "health_check": "/api/health"
        }, 200

    return app
