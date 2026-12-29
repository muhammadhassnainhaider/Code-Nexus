
from auth import is_university_email
from conftest import add_user, login

DOMAINS = ["ucp.edu.pk"]
GOOD = {"name": "Ali Khan", "email": "ali@ucp.edu.pk", "phone": "03001234567", "password": "Password1"}


def test_auth_01_university_email_accepted():
    assert is_university_email("ali@ucp.edu.pk", DOMAINS)
    assert is_university_email("ali@student.ucp.edu.pk", DOMAINS)


def test_auth_02_other_emails_rejected():
    assert not is_university_email("ali@gmail.com", DOMAINS)
    assert not is_university_email("ali@fakeucp.edu.pk", DOMAINS)
    assert not is_university_email("ali.ucp.edu.pk", DOMAINS)
    assert not is_university_email("", DOMAINS)


def test_auth_03_register_valid_student(client, app):
    response = client.post("/api/register", json=GOOD)
    assert response.status_code == 201
    from conftest import query
    row = query(app, "SELECT password_hash FROM users WHERE email = ?", ("ali@ucp.edu.pk",))
    assert row["password_hash"] != "Password1"


def test_auth_04_register_rejects_non_university_email(client):
    response = client.post("/api/register", json={**GOOD, "email": "ali@gmail.com"})
    assert response.status_code == 400


def test_auth_05_password_length_boundary(client):
    assert client.post("/api/register", json={**GOOD, "password": "Pass123"}).status_code == 400
    assert client.post("/api/register", json={**GOOD, "password": "Pass1234"}).status_code == 201


def test_auth_06_register_duplicate_or_missing_fields(client):
    client.post("/api/register", json=GOOD)
    assert client.post("/api/register", json=GOOD).status_code == 409
    assert client.post("/api/register", json={**GOOD, "email": "new@ucp.edu.pk", "name": ""}).status_code == 400


def test_auth_07_login_and_logout(client, app):
    add_user(app, "sara@ucp.edu.pk")
    assert login(client, "sara@ucp.edu.pk").status_code == 200
    assert client.get("/api/me").get_json()["email"] == "sara@ucp.edu.pk"
    client.post("/api/logout")
    assert client.get("/api/me").status_code == 401


def test_auth_08_login_refused(client, app):
    add_user(app, "sara@ucp.edu.pk")
    add_user(app, "bad@ucp.edu.pk", suspended=1)
    assert client.post("/api/login", json={"email": "sara@ucp.edu.pk", "password": "wrong"}).status_code == 401
    assert login(client, "bad@ucp.edu.pk").status_code == 403
