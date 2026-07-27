from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json()

    username = data.get("username")
    password = data.get("password")

    # Temporary credentials for Phase 1 development
    if username == "admin" and password == "password":

        access_token = create_access_token(
            identity=username
        )

        return jsonify({
            "message": "Login successful",
            "access_token": access_token
        }), 200

    return jsonify({
        "message": "Invalid username or password"
    }), 401
