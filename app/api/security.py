from functools import wraps
from flask import request, jsonify, current_app, g

def require_auth(function):

    @wraps(function)
    def decorated(*args, **kwargs):

        authorization = request.headers.get("Authorization", "")

        if not authorization.startswith("Bearer "):
            return jsonify({
                "status": "error",
                "message": "Authentication token is required."
            }), 401

        token = authorization.split(" ", 1)[1].strip()

        if not token:
            return jsonify({
                "status": "error",
                "message": "Authentication token is required."
            }), 401

        auth_service = current_app.config["AUTH_SERVICE"]
        user = auth_service.verify_token(token)

        if user is None:
            return jsonify({
                "status": "error",
                "message": "Invalid or expired authentication token."
            }), 401

        g.current_user = user

        return function(*args, **kwargs)

    return decorated

def require_admin(function):

    @wraps(function)
    @require_auth
    def decorated(*args, **kwargs):

        if g.current_user["role"] != "ADMIN":
            return jsonify({
                "status": "error",
                "message": "Administrator access required."
            }), 403

        return function(*args, **kwargs)

    return decorated
