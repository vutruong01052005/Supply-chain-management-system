from __future__ import annotations

import sqlite3
from typing import Any

from flask import Flask, jsonify, render_template, request

from agri_supply_web.data_access import SupplyChainManager
from agri_supply_web.db import init_db


def register_routes(app: Flask) -> None:
    manager = SupplyChainManager()

    @app.get("/")
    def index() -> str:
        init_db()
        return render_template("index.html")

    @app.get("/api/dashboard")
    def dashboard() -> Any:
        init_db()
        return jsonify(manager.dashboard())

    @app.get("/api/farmers")
    def list_farmers() -> Any:
        init_db()
        return jsonify(manager.repo.list_farmers())

    @app.post("/api/farmers")
    def create_farmer() -> Any:
        init_db()
        return jsonify(manager.repo.create_farmer(request.get_json(force=True))), 201

    @app.get("/api/products")
    def list_products() -> Any:
        init_db()
        return jsonify(manager.repo.list_products())

    @app.post("/api/products")
    def create_product() -> Any:
        init_db()
        return jsonify(manager.repo.create_product(request.get_json(force=True))), 201

    @app.get("/api/warehouses")
    def list_warehouses() -> Any:
        init_db()
        return jsonify(manager.repo.list_warehouses())

    @app.post("/api/warehouses")
    def create_warehouse() -> Any:
        init_db()
        return jsonify(manager.repo.create_warehouse(request.get_json(force=True))), 201

    @app.get("/api/batches")
    def list_batches() -> Any:
        init_db()
        return jsonify(manager.repo.list_batches())

    @app.post("/api/batches")
    def create_batch() -> Any:
        init_db()
        return jsonify(manager.repo.create_batch(request.get_json(force=True))), 201

    @app.get("/api/shipments")
    def list_shipments() -> Any:
        init_db()
        return jsonify(manager.repo.list_shipments())

    @app.post("/api/shipments")
    def create_shipment() -> Any:
        init_db()
        return jsonify(manager.repo.create_shipment(request.get_json(force=True))), 201

    @app.patch("/api/shipments/<shipment_id>/status")
    def update_shipment_status(shipment_id: str) -> Any:
        init_db()
        payload = request.get_json(force=True)
        updated = manager.repo.update_shipment_status(shipment_id, payload["status"], payload.get("actual_arrival_time"))
        if not updated:
            return jsonify({"error": "Không tìm thấy đơn vận chuyển"}), 404
        return jsonify(updated)

    @app.get("/api/batches/<batch_id>/trace")
    def trace_batch(batch_id: str) -> Any:
        init_db()
        result = manager.trace_batch(batch_id)
        if not result:
            return jsonify({"error": "Không tìm thấy lô hàng"}), 404
        return jsonify(result)

    @app.get("/api/alerts")
    def alerts() -> Any:
        init_db()
        return jsonify(manager.alerts())

    @app.post("/api/seed")
    def seed() -> Any:
        init_db()
        return jsonify(manager.seed_database())

    @app.errorhandler(sqlite3.IntegrityError)
    def handle_integrity_error(error: sqlite3.IntegrityError) -> Any:
        return jsonify({"error": f"Dữ liệu không hợp lệ: {error}"}), 400

    @app.errorhandler(KeyError)
    def handle_key_error(error: KeyError) -> Any:
        return jsonify({"error": f"Thiếu trường bắt buộc: {error}"}), 400
