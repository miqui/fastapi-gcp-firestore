from uuid import UUID


def test_create_record_returns_generated_record(client):
    response = client.post("/v1/records", json={})

    assert response.status_code == 201
    payload = response.json()
    assert payload["id"] == "12345678-1234-5678-1234-567812345678"
    assert payload["created_at"] == "2026-01-01T00:00:00Z"


def test_get_record_returns_existing_record(client):
    record_id = UUID("12345678-1234-5678-1234-567812345678")

    response = client.get(f"/v1/records/{record_id}")

    assert response.status_code == 200
    payload = response.json()
    assert payload["id"] == str(record_id)


def test_get_record_returns_404_for_missing_record(client):
    response = client.get("/v1/records/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa")

    assert response.status_code == 404
    assert response.json() == {"detail": "Record not found"}


def test_create_record_returns_503_when_repository_fails(client, stub_repository):
    stub_repository.fail_create = True

    response = client.post("/v1/records", json={})

    assert response.status_code == 503
    assert response.json() == {"detail": "Firestore backend unavailable"}
