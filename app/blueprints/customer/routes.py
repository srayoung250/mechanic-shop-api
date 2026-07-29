from flask import request, jsonify
from marshmallow import ValidationError

from app.extensions import db, limiter
from app.models import Customer, ServiceTicket
from app.blueprints.customer import customer_bp
from app.blueprints.customer.schemas import customer_schema, customers_schema, login_schema
from app.blueprints.service_ticket.schemas import service_tickets_schema
from app.utils import encode_token, token_required


@customer_bp.route("/", methods=["POST"])
def create_customer():
    try:
        customer = customer_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400

    customer.set_password(customer.password)
    db.session.add(customer)
    db.session.commit()
    return customer_schema.jsonify(customer), 201


@customer_bp.route("/login", methods=["POST"])
@limiter.limit("10 per minute")
def login():
    try:
        credentials = login_schema.load(request.json, partial=True, transient=True)
    except ValidationError as e:
        return jsonify(e.messages), 400

    customer = Customer.query.filter_by(email=credentials.email).first()
    if not customer or not customer.check_password(credentials.password):
        return jsonify({"error": "Invalid email or password"}), 401

    token = encode_token(customer.id)
    return jsonify({"token": token, "customer_id": customer.id}), 200


@customer_bp.route("/my-tickets", methods=["GET"])
@token_required
def my_tickets(customer_id):
    tickets = ServiceTicket.query.filter_by(customer_id=customer_id).all()
    return service_tickets_schema.jsonify(tickets), 200


@customer_bp.route("/", methods=["GET"])
def get_customers():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)

    pagination = Customer.query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify(
        {
            "customers": customers_schema.dump(pagination.items),
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "total_pages": pagination.pages,
        }
    ), 200


@customer_bp.route("/<int:id>", methods=["GET"])
def get_customer(id):
    customer = db.session.get(Customer, id)
    if not customer:
        return jsonify({"error": "Customer not found"}), 404
    return customer_schema.jsonify(customer), 200


@customer_bp.route("/<int:id>", methods=["PUT"])
@token_required
def update_customer(customer_id, id):
    if customer_id != id:
        return jsonify({"error": "You may only update your own account"}), 403

    customer = db.session.get(Customer, id)
    if not customer:
        return jsonify({"error": "Customer not found"}), 404

    try:
        customer = customer_schema.load(request.json, instance=customer, partial=True)
    except ValidationError as e:
        return jsonify(e.messages), 400

    if "password" in (request.json or {}):
        customer.set_password(customer.password)

    db.session.commit()
    return customer_schema.jsonify(customer), 200


@customer_bp.route("/<int:id>", methods=["DELETE"])
@token_required
def delete_customer(customer_id, id):
    if customer_id != id:
        return jsonify({"error": "You may only delete your own account"}), 403

    customer = db.session.get(Customer, id)
    if not customer:
        return jsonify({"error": "Customer not found"}), 404

    db.session.delete(customer)
    db.session.commit()
    return jsonify({"message": f"Customer id {id} successfully deleted"}), 200
