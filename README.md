# QR Chef: Digital Menu and Billing System

QR Chef is a Django web application for small lodges and restaurants. Guests scan a
room-specific QR code to open a digital menu, place food orders from their own phone,
and have every order added automatically to their room bill. Staff manage menus, room
orders and billing from an admin dashboard with sales reports and charts.

It was built as a Bachelor of Information Management (BIM) project at Janapriya Multiple
Campus, Tribhuvan University, Nepal. The partner business is anonymized; this repository
uses a fictional "QR Chef Demo Lodge".

- **Project report:** Sharma, P., & Dhungana, B. P. (2025). *QR Chef: Digital Menu and Billing System* (Technical Report). Zenodo. https://doi.org/10.5281/zenodo.24787498
- **Live demo:** https://qrchef.onrender.com/

## Features

- Room-specific QR codes with signed, expiring access tokens (JWT)
- Digital menu by category, cart and order placement
- Food orders combined with room charges into one consolidated bill
- eSewa payment integration (UAT test mode) with a mock fallback, plus cash payment
- Admin dashboard (Django Jazzmin) for menu, rooms, room orders and users
- Date-range sales reports with PDF export, and occupancy, food-sales and revenue charts

## Tech stack

Python, Django 4.2, SQLite (development) or PostgreSQL (production), HTML, CSS,
JavaScript, Bootstrap, ReportLab, qrcode, PyJWT.

## Getting started

```bash
git clone https://github.com/chaseyour-dream/qrchef.git
cd qrchef
python -m venv venv
venv\Scripts\activate          # Windows  (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env          # macOS/Linux: cp .env.example .env, then edit the values
python manage.py migrate
python manage.py createsuperuser
python populate_test_data.py    # optional: sample menu, rooms and orders
python manage.py runserver
```

Open http://localhost:8000/ for the guest site and http://localhost:8000/admin/ for the dashboard.

To print QR codes for each room, set `QR_BASE_URL` in `.env` to your server's address and run
`python restaurant/generate_room_qr.py`.

## Configuration

All secrets are read from environment variables or a `.env` file (see `.env.example`).
Never commit `.env`, the database file or your virtual environment.

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django secret key (required in production) |
| `DEBUG`, `ALLOWED_HOSTS` | Standard Django settings |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | SMTP account for sign-up OTP emails |
| `ESEWA_*` | eSewa merchant settings (defaults are eSewa's public test credentials) |
| `QR_BASE_URL` | Address encoded into the room QR codes |
| `ADMIN_USERNAME`, `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Used by `create_superuser.py` during deployment |

## Deployment

`render.yaml` and `Procfile` deploy the app to Render using `myproject/settings_production.py`.

By default the live demo uses a **SQLite** database that is created during each build and
filled with sample menu items, rooms and orders (`create_superuser.py` runs
`populate_test_data.py` when the database is empty). Anything changed on the live demo is
reset on the next deploy or restart. Set `LOAD_DEMO_DATA=false` to skip the sample data.

To use PostgreSQL instead, set `USE_POSTGRES=true` and `DATABASE_URL`. Set `SECRET_KEY`,
`ADMIN_PASSWORD` and any email or eSewa secrets in the Render dashboard.

## Authors

- Pariwartan Sharma ([ORCID 0009-0007-9783-7091](https://orcid.org/0009-0007-9783-7091))
- Bhim Prasad Dhungana

Supervisor: Mr. Ramesh Chalise, Janapriya Multiple Campus.

## License

MIT. See [LICENSE](LICENSE).
