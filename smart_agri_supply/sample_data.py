from __future__ import annotations

from smart_agri_supply.models import Batch, BatchEvent, Farmer, Product, SensorReading, Shipment, Warehouse


def build_sample_dataset() -> dict[str, list[dict]]:
    farmers = [
        Farmer("FARM-001", "Nguyễn Văn Bình", "Lâm Đồng", 4.5, ["VietGAP"]),
        Farmer("FARM-002", "Trần Thị Lan", "Cần Thơ", 3.2, ["GlobalG.A.P", "Organic"]),
    ]

    products = [
        Product("PROD-001", "Cà chua bi", "Rau củ", (10, 18), (65, 85)),
        Product("PROD-002", "Xoài cát chu", "Trái cây", (12, 16), (70, 90)),
    ]

    warehouses = [
        Warehouse("WH-001", "Kho Đà Lạt", "Lâm Đồng", 15000),
        Warehouse("WH-002", "Trạm trung chuyển Cần Thơ", "Cần Thơ", 12000),
    ]

    batches = [
        Batch(
            batch_id="LOT-001",
            farmer_id="FARM-001",
            product_id="PROD-001",
            harvest_date="2026-03-20",
            quantity_kg=1200,
            quality_grade="A",
            warehouse_id="WH-001",
            current_status="in_transit",
            sensor_readings=[
                SensorReading("2026-03-20T06:30:00Z", 16.2, 78, 62),
                SensorReading("2026-03-21T09:00:00Z", 19.5, 81, 61),
            ],
            events=[
                BatchEvent("2026-03-20T05:30:00Z", "harvested", "Thu hoạch tại trang trại", "Lâm Đồng"),
                BatchEvent("2026-03-20T08:00:00Z", "stored", "Nhập kho tạm", "Kho Đà Lạt"),
                BatchEvent("2026-03-21T06:00:00Z", "in_transit", "Khởi hành đến siêu thị", "Lâm Đồng"),
            ],
        ),
        Batch(
            batch_id="LOT-002",
            farmer_id="FARM-002",
            product_id="PROD-002",
            harvest_date="2026-03-19",
            quantity_kg=900,
            quality_grade="A+",
            warehouse_id="WH-002",
            current_status="stored",
            sensor_readings=[
                SensorReading("2026-03-19T07:00:00Z", 13.5, 76, 58),
                SensorReading("2026-03-20T07:00:00Z", 14.0, 79, 57),
            ],
            events=[
                BatchEvent("2026-03-19T05:00:00Z", "harvested", "Thu hoạch lô xoài", "Cần Thơ"),
                BatchEvent("2026-03-19T10:00:00Z", "stored", "Lưu kho sau sơ chế", "Trạm trung chuyển Cần Thơ"),
            ],
        ),
    ]

    shipments = [
        Shipment(
            shipment_id="SHIP-001",
            batch_id="LOT-001",
            origin="Kho Đà Lạt",
            destination="Siêu thị Co.opmart HCM",
            vehicle_type="Xe tải lạnh",
            status="in_transit",
            departure_time="2026-03-21T06:00:00Z",
            expected_arrival_time="2026-03-21T18:00:00Z",
        ),
        Shipment(
            shipment_id="SHIP-002",
            batch_id="LOT-002",
            origin="Trạm trung chuyển Cần Thơ",
            destination="Nhà máy đóng gói Cần Thơ",
            vehicle_type="Xe tải nhẹ",
            status="scheduled",
            departure_time="2026-03-24T02:00:00Z",
            expected_arrival_time="2026-03-24T04:30:00Z",
        ),
    ]

    return {
        "farmers": [item.to_dict() for item in farmers],
        "products": [item.to_dict() for item in products],
        "warehouses": [item.to_dict() for item in warehouses],
        "batches": [item.to_dict() for item in batches],
        "shipments": [item.to_dict() for item in shipments],
    }
