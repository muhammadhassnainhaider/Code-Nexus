# CarPool – Car Pooling System for University Students

A web app that helps university students in Lahore share rides. Drivers offer rides to campus, riders search and book seats, both rate each other after the ride, and admins check every driver before they can offer rides.

M35376 Software Engineering Theory and Practice · Coursework 2 · Group 2: Code Nexus

![Search page](docs/screenshots/02-search.png)

## What it does

| Feature | Requirement | Owner |
| --- | --- | --- |
| Register with a university email, log in, log out | FR1, FR2, FR3 | Muhammad Hassnain Haider |
| Apply as a driver, admin approves or rejects, admin suspends users | FR4, FR5, FR6, FR20 | Ismail Tariq |
| Offer and cancel rides, search by area, date and time, see driver ratings | FR7, FR8, FR10, FR12 | Subhan Sheikh |
| Request seats, accept or decline, cancel, rate each other | FR9, FR11, FR13 | Hanzla Faisal |
| Notifications, SOS button, report a user | FR15, FR16, FR17 | Abdullah Tariq |

## How it is built (three tiers)

- **Presentation:** HTML, CSS and JavaScript pages in `static/`
- **Application:** a Flask REST API in Python, one file per feature (`auth.py`, `drivers.py`, `rides.py`, `bookings.py`, `notifications.py`, `safety.py`)
- **Data:** an SQLite database (`schema.sql`, `database.py`)

## How to run it

You only need **Python 3.10 or newer**.

```bash
pip install -r requirements.txt
python seed.py        # creates the database with demo data
python app.py         # starts the app
```

Open **http://localhost:5000**. Every demo account's password is `Password123`:

| Email | Role |
| --- | --- |
| sara@ucp.edu.pk | Rider (has a past ride to rate) |
| ahmed@ucp.edu.pk | Approved driver |
| fatima@umt.edu.pk | Approved driver |
| bilal@lums.edu.pk | Driver waiting for approval |
| admin@ucp.edu.pk | Admin |

## How to run the tests

```bash
pytest                                   # 52 tests
pytest --cov=. --cov-report=html         # coverage report in htmlcov/index.html
python perf_test.py                      # speed test (the app must be running)
```

The tests also run automatically on GitHub for every pull request (`.github/workflows/tests.yml`).

## Documents

- [API endpoints](docs/API.md)
- [Test plan](docs/test-plan.md)
