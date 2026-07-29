from flask import request, jsonify
from marshmallow import ValidationError

from app.extensions import db, cache
from app.models import Inventory
from app.blueprints.inventory import inventory_bp
from app.blueprints.inventory.schemas import inventory_schema, inventories_schema
from app.utils import mechanic_token_required


@inventory_bp.route("/", methods=["POST"])
@mechanic_token_required
def create_part(mechanic_id):
    try:
        part = inventory_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400

    db.session.add(part)
    db.session.commit()
    return inventory_schema.jsonify(part), 201


@inventory_bp.route("/", methods=["GET"])
@cache.cached(timeout=60, query_string=True)
def get_parts():
    parts = Inventory.query.all()
    return inventories_schema.jsonify(parts), 200


@inventory_bp.route("/<int:id>", methods=["GET"])
def get_part(id):
    part = db.session.get(Inventory, id)
    if not part:
        return jsonify({"error": "Part not found"}), 404
    return inventory_schema.jsonify(part), 200


@inventory_bp.route("/<int:id>", methods=["PUT"])
@mechanic_token_required
def update_part(mechanic_id, id):
    part = db.session.get(Inventory, id)
    if not part:
        return jsonify({"error": "Part not found"}), 404

    try:
        part = inventory_schema.load(request.json, instance=part, partial=True)
    except ValidationError as e:
        return jsonify(e.messages), 400

    db.session.commit()
    return inventory_schema.jsonify(part), 200


@inventory_bp.route("/<int:id>", methods=["DELETE"])
@mechanic_token_required
def delete_part(mechanic_id, id):
    part = db.session.get(Inventory, id)
    if not part:
        return jsonify({"error": "Part not found"}), 404

    db.session.delete(part)
    db.session.commit()
    return jsonify({"message": f"Part id {id} successfully deleted"}), 200
