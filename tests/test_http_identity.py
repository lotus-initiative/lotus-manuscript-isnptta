import http_identity


def test_no_contact_by_default(monkeypatch):
    monkeypatch.delenv("LOTUS_CONTACT", raising=False)
    assert "mailto" not in http_identity.user_agent()


def test_contact_from_environment(monkeypatch):
    monkeypatch.setenv("LOTUS_CONTACT", "team@example.org")
    assert http_identity.user_agent().endswith("; mailto:team@example.org)")
