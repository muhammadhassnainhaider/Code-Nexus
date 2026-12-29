import database
from conftest import add_user, login
from notifications import add_notification


def test_ntf_01_user_sees_own_notifications(client, app):
    """T-NTF-01: a user sees their own notifications, newest first, and not other people's."""
    sara = add_user(app, "sara@ucp.edu.pk")
    other = add_user(app, "other@ucp.edu.pk")
    with app.app_context():
        add_notification(sara, "first")
        add_notification(sara, "second")
        add_notification(other, "not for Sara")
        database.get_db().commit()
    login(client, "sara@ucp.edu.pk")
    messages = [n["message"] for n in client.get("/api/notifications").get_json()]
    assert messages == ["second", "first"]


def test_ntf_02_mark_all_read(client, app):
    """T-NTF-02: 'mark all as read' marks every notification as read."""
    sara = add_user(app, "sara@ucp.edu.pk")
    with app.app_context():
        add_notification(sara, "hello")
        database.get_db().commit()
    login(client, "sara@ucp.edu.pk")
    client.post("/api/notifications/read")
    assert client.get("/api/notifications").get_json()[0]["is_read"] == 1


def test_ntf_03_must_be_logged_in(client):
    """T-NTF-03: notifications need a login."""
    assert client.get("/api/notifications").status_code == 401
