import s3_storage


def test_delete_file(monkeypatch):
    # Fake S3 client
    class FakeS3Client:
        def delete_object(self, Bucket, Key):
            assert Bucket == s3_storage.BUCKET_NAME
            assert Key == "uploads/sample.txt"

    # Replace real AWS connection
    monkeypatch.setattr(
        s3_storage,
        "get_s3_client",
        lambda: FakeS3Client()
    )

    success, message = s3_storage.delete_file(
        "uploads/sample.txt"
    )

    assert success is True
    assert "Deleted successfully" in message


def test_delete_file_rejects_invalid_path():
    success, message = s3_storage.delete_file(
        "../private.txt"
    )

    assert success is False
    assert message == "Invalid S3 object path."