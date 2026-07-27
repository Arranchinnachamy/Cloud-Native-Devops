from flask_jwt_extended import jwt_required

from flask import current_app

from app.services.redis_service import (
    get_cache,
    set_cache,
    delete_cache
)
from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models.employee import Employee


employees_bp = Blueprint(
    "employees",
    __name__,
    url_prefix="/api/employees"
)


# GET ALL EMPLOYEES
@employees_bp.route("", methods=["GET"])
@jwt_required()
def get_employees():

    cached = get_cache("employees")

    if cached is not None:
        current_app.logger.info("Redis Cache HIT")
        return jsonify(cached), 200

    current_app.logger.info("Redis Cache MISS")

    employees = Employee.query.all()

    result = [
        employee.to_dict()
        for employee in employees
    ]

    set_cache("employees", result)

    return jsonify(result), 200


# GET EMPLOYEE BY ID
@employees_bp.route("/<int:employee_id>", methods=["GET"])
@jwt_required()
def get_employee(employee_id):

    employee = db.session.get(
        Employee,
        employee_id
    )

    if not employee:
        return jsonify({
            "error": "Employee not found"
        }), 404

    return jsonify(
        employee.to_dict()
    ), 200


# CREATE EMPLOYEE
@employees_bp.route("", methods=["POST"])
@jwt_required()
def create_employee():

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Request body is required"
        }), 400

    required_fields = [
        "name",
        "email",
        "department",
        "role"
    ]

    for field in required_fields:

        if field not in data:
            return jsonify({
                "error": f"{field} is required"
            }), 400

    existing_employee = Employee.query.filter_by(
        email=data["email"]
    ).first()

    if existing_employee:
        return jsonify({
            "error": "Employee with this email already exists"
        }), 409

    employee = Employee(
        name=data["name"],
        email=data["email"],
        department=data["department"],
        role=data["role"]
    )

    db.session.add(employee)

    db.session.commit()

    delete_cache("employees")

    return jsonify(
        employee.to_dict()
    ), 201


# UPDATE EMPLOYEE
@employees_bp.route("/<int:employee_id>", methods=["PUT"])
@jwt_required()
def update_employee(employee_id):

    employee = db.session.get(
        Employee,
        employee_id
    )

    if not employee:
        return jsonify({
            "error": "Employee not found"
        }), 404

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Request body is required"
        }), 400

    employee.name = data.get(
        "name",
        employee.name
    )

    employee.email = data.get(
        "email",
        employee.email
    )

    employee.department = data.get(
        "department",
        employee.department
    )

    employee.role = data.get(
        "role",
        employee.role
    )

    db.session.commit()

    delete_cache("employees")

    return jsonify(
        employee.to_dict()
    ), 200


# DELETE EMPLOYEE
@employees_bp.route("/<int:employee_id>", methods=["DELETE"])
@jwt_required()
def delete_employee(employee_id):

    employee = db.session.get(
        Employee,
        employee_id
    )

    if not employee:
        return jsonify({
            "error": "Employee not found"
        }), 404

    db.session.delete(employee)

    db.session.commit()

    delete_cache("employees")

    return jsonify({
        "message": "Employee deleted successfully"
    }), 200
