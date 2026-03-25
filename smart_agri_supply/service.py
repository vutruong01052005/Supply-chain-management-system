from __future__ import annotations

from collections import defaultdict

from smart_agri_supply.models import (
    Batch,
    BatchEvent,
    Farmer,
    Product,
    Shipment,
    Warehouse,
    batch_from_dict,
    farmer_from_dict,
    product_from_dict,
    shipment_from_dict,
    utc_now,
    warehouse_from_dict,
)
from smart_agri_supply.sample_data import build_sample_dataset
from smart_agri_supply.storage import JsonStorage


class SupplyChainService:
    def __init__(self, storage: JsonStorage) -> None:
        self.storage = storage

    def seed_data(self) -> None:
        self.storage.save(build_sample_dataset())

    def _load_entities(self) -> tuple[list[Farmer], list[Product], list[Warehouse], list[Batch], list[Shipment]]:
        raw = self.storage.load()
        return (
            [farmer_from_dict(item) for item in raw["farmers"]],
            [product_from_dict(item) for item in raw["products"]],
            [warehouse_from_dict(item) for item in raw["warehouses"]],
            [batch_from_dict(item) for item in raw["batches"]],
            [shipment_from_dict(item) for item in raw["shipments"]],
        )

    def dashboard(self) -> dict[str, object]:
        farmers, products, warehouses, batches, shipments = self._load_entities()
        inventory_by_warehouse: dict[str, float] = defaultdict(float)
        for batch in batches:
            if batch.current_status in {"stored", "in_transit", "delivered"}:
                inventory_by_warehouse[batch.warehouse_id] += batch.quantity_kg

        active_shipments = [shipment for shipment in shipments if shipment.status not in {"delivered", "cancelled"}]
        return {
            "total_farmers": len(farmers),
            "total_products": len(products),
            "total_batches": len(batches),
            "total_harvest_kg": sum(batch.quantity_kg for batch in batches),
            "inventory_by_warehouse": dict(inventory_by_warehouse),
            "active_shipments": active_shipments,
            "warehouse_utilization": {
                warehouse.warehouse_id: round((inventory_by_warehouse.get(warehouse.warehouse_id, 0) / warehouse.capacity_kg) * 100, 2)
                for warehouse in warehouses
            },
        }

    def trace_batch(self, batch_id: str) -> dict[str, object] | None:
        farmers, products, warehouses, batches, shipments = self._load_entities()
        farmer_map = {item.farmer_id: item for item in farmers}
        product_map = {item.product_id: item for item in products}
        warehouse_map = {item.warehouse_id: item for item in warehouses}

        batch = next((item for item in batches if item.batch_id == batch_id), None)
        if not batch:
            return None

        shipment = next((item for item in shipments if item.batch_id == batch_id), None)
        return {
            "batch": batch,
            "farmer": farmer_map[batch.farmer_id],
            "product": product_map[batch.product_id],
            "warehouse": warehouse_map[batch.warehouse_id],
            "shipment": shipment,
        }

    def sensor_alerts(self) -> list[dict[str, object]]:
        _, products, _, batches, _ = self._load_entities()
        product_map = {item.product_id: item for item in products}
        alerts: list[dict[str, object]] = []

        for batch in batches:
            product = product_map[batch.product_id]
            min_temp, max_temp = product.target_temperature_c
            min_humidity, max_humidity = product.target_humidity_pct
            for reading in batch.sensor_readings:
                if reading.temperature_c < min_temp or reading.temperature_c > max_temp:
                    alerts.append(
                        {
                            "batch_id": batch.batch_id,
                            "type": "temperature",
                            "message": f"Nhiet do {reading.temperature_c}C vuot nguong {min_temp}-{max_temp}C",
                            "timestamp": reading.timestamp,
                        }
                    )
                if reading.humidity_pct < min_humidity or reading.humidity_pct > max_humidity:
                    alerts.append(
                        {
                            "batch_id": batch.batch_id,
                            "type": "humidity",
                            "message": f"Do am {reading.humidity_pct}% vuot nguong {min_humidity}-{max_humidity}%",
                            "timestamp": reading.timestamp,
                        }
                    )
        return alerts

    def list_shipments(self) -> list[Shipment]:
        return self._load_entities()[-1]

    def update_shipment_status(self, shipment_id: str, new_status: str) -> Shipment | None:
        raw = self.storage.load()
        shipment_data = next((item for item in raw["shipments"] if item["shipment_id"] == shipment_id), None)
        if not shipment_data:
            return None

        shipment_data["status"] = new_status
        if new_status == "delivered":
            shipment_data["actual_arrival_time"] = utc_now()

        batch_data = next((item for item in raw["batches"] if item["batch_id"] == shipment_data["batch_id"]), None)
        if batch_data:
            batch_data["current_status"] = new_status
            batch_data.setdefault("events", []).append(
                BatchEvent(
                    timestamp=utc_now(),
                    status=new_status,
                    note=f"Cap nhat trang thai van chuyen thanh {new_status}",
                    location=shipment_data["destination"] if new_status == "delivered" else shipment_data["origin"],
                ).to_dict()
            )

        self.storage.save(raw)
        return shipment_from_dict(shipment_data)
