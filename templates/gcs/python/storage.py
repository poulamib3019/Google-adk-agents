from google.cloud import storage


def upload_bytes(bucket: str, key: str, data: bytes, content_type: str) -> str:
    client = storage.Client()
    blob = client.bucket(bucket).blob(key)
    blob.upload_from_string(data, content_type=content_type)
    return f"gs://{bucket}/{key}"


def download_bytes(bucket: str, key: str) -> bytes:
    return storage.Client().bucket(bucket).blob(key).download_as_bytes()


def exists(bucket: str, key: str) -> bool:
    return storage.Client().bucket(bucket).blob(key).exists()
