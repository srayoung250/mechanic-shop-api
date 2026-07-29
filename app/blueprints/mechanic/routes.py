from flask import request, jsonify
from marshmallow import ValidationError
from sqlalchemy import func

from app.extensions import db, limiter, cache
from app.models import Mechanic, service_mechanics
from app.blueprints.mechanic import mechanic_bp
from app.blueprints.mechanic.schemas import mechanic_schema, mechanics_schema, mechanic_login_schema
from app.utils import encode_mechanic_token, mechanic_token_required


@mechanic_bp.route("/", methods=["POST"])
def create_mechanic():
    try:
        mechanic = mechanic_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400

    mechanic.set_password(mechanic.password)
    db.session.add(mechanic)
    db.session.commit()
    return mechanic_schema.jsonify(mechanic), 201


@mechanic_bp.route("/login", methods=["POST"])
@limiter.limit("10 per minute")
def login():
    try:
        credentials = mechanic_login_schema.load(request.json, partial=True, transient=True)
    except ValidationError as e:
        return jsonify(e.messages), 400

    mechanic = Mechanic.query.filter_by(email=credentials.email).first()
    if not mechanic or not mechanic.check_password(credentials.password):
        return jsonify({"error": "Invalid email or password"}), 401

    token = encode_mechanic_token(mechanic.id)
    return jsonify({"token": token, "mechanic_id": mechanic.id}), 200


@mechanic_bp.route("/", methods=["GET"])
def get_mechanics():
    mechanics = Mechanic.query.all()
    return mechanics_schema.jsonify(mechanics), 200


@mechanic_bp.route("/most-tickets", methods=["GET"])
@cache.cached(timeout=60)
def mechanics_by_ticket_count():
    results = (
        db.session.query(Mechanic, func.count(service_mechanics.c.service_ticket_id).label("ticket_count"))
        .outerjoin(service_mechanics, Mechanic.id == service_mechanics.c.mechanic_id)
        .group_by(Mechanic.id)
        .order_by(func.count(service_mechanics.c.service_ticket_id).desc())
        .all()
    )

    data = []
    for mechanic, ticket_count in results:
        entry = mechanic_schema.dump(mechanic)
        entry["ticket_count"] = ticket_count
        data.append(entry)

    return jsonify(data), 200


@mechanic_bp.route("/<int:id>", methods=["PUT"])
@mechanic_token_required
def update_mechanic(mechanic_id, id):
    mechanic = db.session.get(Mechanic, id)
    if not mechanic:
        return jsonify({"error": "Mechanic not found"}), 404

    try:
        mechanic = mechanic_schema.load(request.json, instance=mechanic, partial=True)
    except ValidationError as e:
        return jsonify(e.messages), 400

    if "password" in (request.json or {}):
        mechanic.set_password(mechanic.password)

    db.session.commit()
    return mechanic_schema.jsonify(mechanic), 200


@mechanic_bp.route("/<int:id>", methods=["DELETE"])
@mechanic_token_required
def delete_mechanic(mechanic_id, id):
    mechanic = db.session.get(Mechanic, id)
    if not mechanic:
        return jsonify({"error": "Mechanic not found"}), 404

    db.session.delete(mechanic)
    db.session.commit()
    return jsonify({"message": f"Mechanic id {id} successfully deleted"}), 200
