import nvidia_engine


def test_chat_with_nvidia_messages(monkeypatch):
    # Provide a fake API key for testing
    monkeypatch.setattr(
        nvidia_engine,
        "NVIDIA_API_KEY",
        "test-api-key"
    )

    # Fake NVIDIA API response
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "choices": [
                    {
                        "message": {
                            "content": "Deep learning uses neural networks."
                        }
                    }
                ]
            }

    # Replace the real HTTP request
    def fake_post(url, headers, json, timeout):
        assert url == nvidia_engine.INVOKE_URL
        assert headers["Authorization"] == "Bearer test-api-key"
        assert json["messages"][0]["role"] == "user"
        return FakeResponse()

    monkeypatch.setattr(
        nvidia_engine.requests,
        "post",
        fake_post
    )

    messages = [
        {
            "role": "user",
            "content": "Explain deep learning."
        }
    ]

    answer = nvidia_engine.chat_with_nvidia_messages(messages)

    assert answer == "Deep learning uses neural networks."


def test_missing_nvidia_api_key(monkeypatch):
    monkeypatch.setattr(
        nvidia_engine,
        "NVIDIA_API_KEY",
        None
    )

    try:
        nvidia_engine.chat_with_nvidia_messages([])
        assert False, "Expected ValueError"
    except ValueError as error:
        assert "API key not found" in str(error)