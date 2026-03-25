from __future__ import annotations

from collections import defaultdict
from typing import Any

from smart_agri_supply.sample_data import build_sample_dataset

from agri_supply_web.db import get_db


def row_to_dict(row: Any) -> dict[str, Any]:
    return dict(row)


class SupplyChainDataAccess:
    def list_farmers(self) -> list[dict[str, Any]]:
        rows = get_db().execute("SELECT * FROM farmers ORDER BY name").fetchall()
        return [row_to_dict(row) | {"certifications": row["certifications"].split(",") if row["certifications"] else []} for row in rows]

    def create_farmer(self, payload: dict[str, Any]) -> dict[str, Any]:
        db = get_db()
        db.execute(
            "INSERT INTO farmers (farmer_id, name, location, farm_size_hectare, certifications) VALUES (?, ?, ?, ?, ?)",
            (
                payload["farmer_id"],
                payload["name"],
                payload["location"],
                payload["farm_size_hectare"],
                ",".join(payload.get("certifications", [])),
            ),
        )
        db.commit()
        return self.get_farmer(payload["farmer_id"])

    def get_farmer(self, farmer_id: str) -> dict[str, Any] | None:
        row = get_db().execute("SELECT * FROM farmers WHERE farmer_id = ?", (farmer_id,)).fetchone()
        if not row:
            return None
        return row_to_dict(row) | {"certifications": row["certifications"].split(",") if row["certifications"] else []}

    def list_products(self) -> list[dict[str, Any]]:
        rows = get_db().execute("SELECT * FROM products ORDER BY name").fetchall()
        return [row_to_dict(row) | {"target_temperature_c": [row["target_temp_min"], row["target_temp_max"]], "target_humidity_pct": [row["target_humidity_min"], row["target_humidity_max"]]} for row in rows]

    def create_product(self, payload: dict[str, Any]) -> dict[str, Any]:
        db = get_db()
        db.execute(
            "INSERT INTO products (product_id, name, category, target_temp_min, target_temp_max, target_humidity_min, target_humidity_max) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                payload["product_id"],
                payload["name"],
                payload["category"],
                payload["target_temperature_c"][0],
                payload["target_temperature_c"][1],
                payload["target_humidity_pct"][0],
                payload["target_humidity_pct"][1],
            ),
        )
        db.commit()
        return self.get_product(payload["product_id"])

    def get_product(self, product_id: str) -> dict[str, Any] | None:
        row = get_db().execute("SELECT * FROM products WHERE product_id = ?", (product_id,)).fetchone()
        if not row:
            return None
        return row_to_dict(row) | {"target_temperature_c": [row["target_temp_min"], row["target_temp_max"]], "target_humidity_pct": [row["target_humidity_min"], row["target_humidity_max"]]}

    def list_warehouses(self) -> list[dict[str, Any]]:
        rows = get_db().execute("SELECT * FROM warehouses ORDER BY name").fetchall()
        return [row_to_dict(row) for row in rows]

    def create_warehouse(self, payload: dict[str, Any]) -> dict[str, Any]:
        db = get_db()
        db.execute(
            "INSERT INTO warehouses (warehouse_id, name, location, capacity_kg) VALUES (?, ?, ?, ?)",
            (payload["warehouse_id"], payload["name"], payload["location"], payload["capacity_kg"]),
        )
        db.commit()
        return self.get_warehouse(payload["warehouse_id"])

    def get_warehouse(self, warehouse_id: str) -> dict[str, Any] | None:
        row = get_db().execute("SELECT * FROM warehouses WHERE warehouse_id = ?", (warehouse_id,)).fetchone()
        return row_to_dict(row) if row else None

    def list_batches(self) -> list[dict[str, Any]]:
        rows = get_db().execute(
            """
            SELECT b.*, f.name AS farmer_name, p.name AS product_name, w.name AS warehouse_name
            FROM batches b
            JOIN farmers f ON f.farmer_id = b.farmer_id
            JOIN products p ON p.product_id = b.product_id
            JOIN warehouses w ON w.warehouse_id = b.warehouse_id
            ORDER BY b.harvest_date DESC, b.batch_id
            """
        ).fetchall()
        return [row_to_dict(row) for row in rows]

    def create_batch(self, payload: dict[str, Any]) -> dict[str, Any]:
        db = get_db()
        db.execute(
            """
            INSERT INTO batches (
                batch_id, farmer_id, product_id, harvest_date, quantity_kg, quality_grade, warehouse_id, current_status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload["batch_id"],
                payload["farmer_id"],
                payload["product_id"],
                payload["harvest_date"],
                payload["quantity_kg"],
                payload["quality_grade"],
                payload["warehouse_id"],
                payload["current_status"],
            ),
        )
        for reading in payload.get("sensor_readings", []):
            db.execute(
                "INSERT INTO sensor_readings (batch_id, timestamp, temperature_c, humidity_pct, soil_moisture_pct) VALUES (?, ?, ?, ?, ?)",
                (payload["batch_id"], reading["timestamp"], reading["temperature_c"], reading["humidity_pct"], reading["soil_moisture_pct"]),
            )
        for event in payload.get("events", []):
            db.execute(
                "INSERT INTO batch_events (batch_id, timestamp, status, note, location) VALUES (?, ?, ?, ?, ?)",
                (payload["batch_id"], event["timestamp"], event["status"], event["note"], event["location"]),
            )
        db.commit()
        return self.get_batch(payload["batch_id"])

    def get_batch(self, batch_id: str) -> dict[str, Any] | None:
        row = get_db().execute(
            """
            SELECT b.*, f.name AS farmer_name, p.name AS product_name, w.name AS warehouse_name
            FROM batches b
            JOIN farmers f ON f.farmer_id = b.farmer_id
            JOIN products p ON p.product_id = b.product_id
            JOIN warehouses w ON w.warehouse_id = b.warehouse_id
            WHERE b.batch_id = ?
            """,
            (batch_id,),
        ).fetchone()
        if not row:
            return None
        batch = row_to_dict(row)
        batch["sensor_readings"] = [row_to_dict(item) for item in get_db().execute("SELECT timestamp, temperature_c, humidity_pct, soil_moisture_pct FROM sensor_readings WHERE batch_id = ? ORDER BY timestamp", (batch_id,)).fetchall()]
        batch["events"] = [row_to_dict(item) for item in get_db().execute("SELECT timestamp, status, note, location FROM batch_events WHERE batch_id = ? ORDER BY timestamp", (batch_id,)).fetchall()]
        return batch

    def list_shipments(self) -> list[dict[str, Any]]:
        rows = get_db().execute(
            """
            SELECT s.*, p.name AS product_name
            FROM shipments s
            JOIN batches b ON b.batch_id = s.batch_id
            JOIN products p ON p.product_id = b.product_id
            ORDER BY s.departure_time DESC
            """
        ).fetchall()
        return [row_to_dict(row) for row in rows]

    def create_shipment(self, payload: dict[str, Any]) -> dict[str, Any]:
        db = get_db()
        db.execute(
            """
            INSERT INTO shipments (
                shipment_id, batch_id, origin, destination, vehicle_type, status, departure_time,
                expected_arrival_time, actual_arrival_time
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload["shipment_id"],
                payload["batch_id"],
                payload["origin"],
                payload["destination"],
                payload["vehicle_type"],
                payload["status"],
                payload["departure_time"],
                payload["expected_arrival_time"],
                payload.get("actual_arrival_time"),
            ),
        )
        db.execute("UPDATE batches SET current_status = ? WHERE batch_id = ?", (payload["status"], payload["batch_id"]))
        db.execute(
            "INSERT INTO batch_events (batch_id, timestamp, status, note, location) VALUES (?, ?, ?, ?, ?)",
            (payload["batch_id"], payload["departure_time"], payload["status"], f"Tạo đơn vận chuyển {payload['shipment_id']}", payload["origin"]),
        )
        db.commit()
        return self.get_shipment(payload["shipment_id"])

    def get_shipment(self, shipment_id: str) -> dict[str, Any] | None:
        row = get_db().execute("SELECT * FROM shipments WHERE shipment_id = ?", (shipment_id,)).fetchone()
        return row_to_dict(row) if row else None

    def update_shipment_status(self, shipment_id: str, status: str, actual_arrival_time: str | None) -> dict[str, Any] | None:
        db = get_db()
        shipment = self.get_shipment(shipment_id)
        if not shipment:
            return None
        arrival = actual_arrival_time or shipment.get("actual_arrival_time")
        if status == "delivered" and not arrival:
            arrival = shipment["expected_arrival_time"]
        db.execute("UPDATE shipments SET status = ?, actual_arrival_time = ? WHERE shipment_id = ?", (status, arrival, shipment_id))
        db.execute("UPDATE batches SET current_status = ? WHERE batch_id = ?", (status, shipment["batch_id"]))
        db.execute(
            "INSERT INTO batch_events (batch_id, timestamp, status, note, location) VALUES (?, ?, ?, ?, ?)",
            (shipment["batch_id"], arrival or shipment["expected_arrival_time"], status, f"Cập nhật đơn vận chuyển {shipment_id} thành {status}", shipment["destination"] if status == "delivered" else shipment["origin"]),
        )
        db.commit()
        return self.get_shipment(shipment_id)

    def clear_all(self) -> None:
        db = get_db()
        for table in ["shipments", "batch_events", "sensor_readings", "batches", "warehouses", "products", "farmers"]:
            db.execute(f"DELETE FROM {table}")
        db.commit()


class SupplyChainManager:
    def __init__(self) -> None:
        self.repo = SupplyChainDataAccess()

    def dashboard(self) -> dict[str, Any]:
        farmers = self.repo.list_farmers()
        products = self.repo.list_products()
        warehouses = self.repo.list_warehouses()
        batches = self.repo.list_batches()
        shipments = self.repo.list_shipments()

        inventory_by_warehouse: dict[str, float] = defaultdict(float)
        for batch in batches:
            inventory_by_warehouse[batch["warehouse_name"]] += batch["quantity_kg"]

        warehouse_utilization = {}
        for warehouse in warehouses:
            used = inventory_by_warehouse.get(warehouse["name"], 0)
            warehouse_utilization[warehouse["warehouse_id"]] = round((used / warehouse["capacity_kg"]) * 100, 2) if warehouse["capacity_kg"] else 0

        return {
            "total_farmers": len(farmers),
            "total_products": len(products),
            "total_batches": len(batches),
            "total_shipments": len(shipments),
            "total_harvest_kg": round(sum(batch["quantity_kg"] for batch in batches), 2),
            "inventory_by_warehouse": dict(inventory_by_warehouse),
            "warehouse_utilization": warehouse_utilization,
            "active_shipments": [shipment for shipment in shipments if shipment["status"] not in {"delivered", "cancelled"}],
        }

    def trace_batch(self, batch_id: str) -> dict[str, Any] | None:
        batch = self.repo.get_batch(batch_id)
        if not batch:
            return None
        shipment = next((item for item in self.repo.list_shipments() if item["batch_id"] == batch_id), None)
        return {"batch": batch, "shipment": shipment}

    def alerts(self) -> list[dict[str, Any]]:
        products = {item["product_id"]: item for item in self.repo.list_products()}
        alerts: list[dict[str, Any]] = []
        for batch in self.repo.list_batches():
            detail = self.repo.get_batch(batch["batch_id"])
            if not detail:
                continue
            product = products[batch["product_id"]]
            min_temp, max_temp = product["target_temperature_c"]
            min_humidity, max_humidity = product["target_humidity_pct"]
            for reading in detail["sensor_readings"]:
                if reading["temperature_c"] < min_temp or reading["temperature_c"] > max_temp:
                    alerts.append({
                        "batch_id": batch["batch_id"],
                        "product_name": batch["product_name"],
                        "type": "temperature",
                        "timestamp": reading["timestamp"],
                        "message": f"Nhiệt độ {reading['temperature_c']}C vượt ngưỡng {min_temp}-{max_temp}C",
                    })
                if reading["humidity_pct"] < min_humidity or reading["humidity_pct"] > max_humidity:
                    alerts.append({
                        "batch_id": batch["batch_id"],
                        "product_name": batch["product_name"],
                        "type": "humidity",
                        "timestamp": reading["timestamp"],
                        "message": f"Độ ẩm {reading['humidity_pct']}% vượt ngưỡng {min_humidity}-{max_humidity}%",
                    })
        return alerts

    def seed_database(self) -> dict[str, Any]:
        dataset = build_sample_dataset()
        self.repo.clear_all()
        for farmer in dataset["farmers"]:
            self.repo.create_farmer(farmer)
        for product in dataset["products"]:
            self.repo.create_product(product)
        for warehouse in dataset["warehouses"]:
            self.repo.create_warehouse(warehouse)
        for batch in dataset["batches"]:
            self.repo.create_batch(batch)
        for shipment in dataset["shipments"]:
            self.repo.create_shipment(shipment)
        return {"message": "Đã nạp dữ liệu mẫu vào database SQLite."}
