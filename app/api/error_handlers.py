import time
import logging
from flask import jsonify, request, g, current_app
from werkzeug.exceptions import HTTPException

def register_error_handlers(app):
    if not app.logger.handlers:
        logging.basicConfig(
            level=logging.INFO,
            format=(
                "%(asctime)s | %(levelname)s | "
                "%(name)s | %(message)s"
            )
        )

    @app.before_request
    def start_request_timer():
        g.request_started_at = time.perf_counter()

    @app.after_request
    def log_request(response):

        started_at = getattr(
            g,
            "request_started_at",
            None
        )

        if started_at is not None:
            duration_ms = (
                time.perf_counter() - started_at
            ) * 1000

            current_app.logger.info(
                "%s %s | Status: %s | Duration: %.2f ms",
                request.method,
                request.path,
                response.status_code,
                duration_ms
            )

        return response
    
    @app.errorhandler(HTTPException)
    def handle_http_error(error):

        return jsonify({
            "status": "error",
            "message": error.description,
            "error_code": error.code
        }), error.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):

        current_app.logger.exception(
            "Unexpected API error occurred."
        )

        return jsonify({
            "status": "error",
            "message": "An internal server error occurred.",
            "error_code": 500
        }), 500
