# He thong quan ly chuoi cung ung trong nong nghiep thong minh

Day la ung dung full-stack gom backend, frontend va database SQLite cho bai toan quan ly chuoi cung ung trong nong nghiep thong minh.

## Thanh phan he thong

- Backend: Flask REST API
- Frontend: HTML, CSS, JavaScript thuan
- Database: SQLite
- Du lieu mau: tai su dung bo du lieu nong ho, lo thu hoach, kho va van chuyen

## Chuc nang

- Quan ly nong ho, san pham, kho, lo hang va don van chuyen
- Dashboard tong quan ve san luong, ton kho va don dang hoat dong
- Truy xuat nguon goc cua mot lo hang
- Canh bao cam bien ve nhiet do va do am
- Cap nhat trang thai don van chuyen va dong bo sang lo hang

## Cau truc

- `app.py`: diem vao de chay web app
- `requirements.txt`: phu thuoc
- `agri_supply_web/`: backend Flask va frontend static/templates
- `smart_agri_supply/`: model va du lieu mau duoc tai su dung
- `instance/agri_supply.sqlite3`: file database duoc tao khi chay

## Cai dat va chay

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
flask --app app init-db
flask --app app run
```

Mo trinh duyet tai `http://127.0.0.1:5000`, sau do bam `Nap du lieu mau`.

## API chinh

- `GET /api/dashboard`
- `GET, POST /api/farmers`
- `GET, POST /api/products`
- `GET, POST /api/warehouses`
- `GET, POST /api/batches`
- `GET, POST /api/shipments`
- `PATCH /api/shipments/<shipment_id>/status`
- `GET /api/batches/<batch_id>/trace`
- `GET /api/alerts`
- `POST /api/seed`
