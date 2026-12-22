
from computer_agent import open_application


def test_open_calculator(monkeypatch):
    """Test calculator launch without opening the real application."""

    calls = []

    def fake_popen(command, shell):
        calls.append((command, shell))

    monkeypatch.setattr(
        "computer_agent.subprocess.Popen",
        fake_popen
    )

    result = open_application("calculator")

    assert result["success"] is True
    assert calls == [(["calc.exe"], False)]


def test_disallowed_application():
    result = open_application("unknown_app")

    assert result["success"] is False
    assert result["message"] == "This application is not allowed."


def test_invalid_application_name():
    result = open_application(123)

    assert result["success"] is False
    assert result["message"] == "Invalid application name."
