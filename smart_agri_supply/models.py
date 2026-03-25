from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any


def utc_now() -> str:
    return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


@dataclass
class Farmer:
    farmer_id: str
    name: str
    location: str
    farm_size_hectare: float
    certifications: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Product:
    product_id: str
    name: str
    category: str
    target_temperature_c: tuple[float, float]
    target_humidity_pct: tuple[float, float]

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["target_temperature_c"] = list(self.target_temperature_c)
        data["target_humidity_pct"] = list(self.target_humidity_pct)
        return data


@dataclass
class SensorReading:
    timestamp: str
    temperature_c: float
    humidity_pct: float
    soil_moisture_pct: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class BatchEvent:
    timestamp: str
    status: str
    note: str
    location: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Batch:
    batch_id: str
    farmer_id: str
    product_id: str
    harvest_date: str
    quantity_kg: float
    quality_grade: str
    warehouse_id: str
    current_status: str
    sensor_readings: list[SensorReading] = field(default_factory=list)
    events: list[BatchEvent] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["sensor_readings"] = [reading.to_dict() for reading in self.sensor_readings]
        data["events"] = [event.to_dict() for event in self.events]
        return data


@dataclass
class Warehouse:
    warehouse_id: str
    name: str
    location: str
    capacity_kg: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Shipment:
    shipment_id: str
    batch_id: str
    origin: str
    destination: str
    vehicle_type: str
    status: str
    departure_time: str
    expected_arrival_time: str
    actual_arrival_time: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def batch_from_dict(data: dict[str, Any]) -> Batch:
    return Batch(
        batch_id=data["batch_id"],
        farmer_id=data["farmer_id"],
        product_id=data["product_id"],
        harvest_date=data["harvest_date"],
        quantity_kg=data["quantity_kg"],
        quality_grade=data["quality_grade"],
        warehouse_id=data["warehouse_id"],
        current_status=data["current_status"],
        sensor_readings=[SensorReading(**item) for item in data.get("sensor_readings", [])],
        events=[BatchEvent(**item) for item in data.get("events", [])],
    )


def farmer_from_dict(data: dict[str, Any]) -> Farmer:
    return Farmer(**data)


def product_from_dict(data: dict[str, Any]) -> Product:
    return Product(
        product_id=data["product_id"],
        name=data["name"],
        category=data["category"],
        target_temperature_c=tuple(data["target_temperature_c"]),
        target_humidity_pct=tuple(data["target_humidity_pct"]),
    )


def warehouse_from_dict(data: dict[str, Any]) -> Warehouse:
    return Warehouse(**data)


def shipment_from_dict(data: dict[str, Any]) -> Shipment:
    return Shipment(**data)
