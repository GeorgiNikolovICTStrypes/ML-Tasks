# PasteVault — API walkthrough

The following calls use Django REST Framework **Token** authentication. The server returns a token from `/api/v1/auth/login`; it must be used in the `Authorization: Token ...` header. Authentication is already implemented in the starter; paste operations are the exercise.

```bash
curl -i http://127.0.0.1:8000/health
curl -i -X POST http://127.0.0.1:8000/api/v1/auth/register -H 'Content-Type: application/json' -d '{"username":"dana","email":"dana@example.test","password":"Password123!"}'
curl -i -X POST http://127.0.0.1:8000/api/v1/auth/login -H 'Content-Type: application/json' -d '{"username":"dana","password":"Password123!"}'
```

Create a paste (candidate implementation):

```http
POST /api/v1/pastes
Authorization: Token <your_token>
Content-Type: application/json

{"title":"API design notes","content":"Use proper HTTP status codes.","visibility":"UNLISTED","expires_at":"2027-04-10T12:00:00Z"}
```

Example successful create response:

```json
{"id":"683e48aa-aebb-4c78-8360-c0f3092a7917","author_id":1,"title":"API design notes","content":"Use proper HTTP status codes.","visibility":"UNLISTED","expires_at":"2027-04-10T12:00:00Z","created_at":"2027-04-01T10:00:00Z","updated_at":"2027-04-01T10:00:00Z"}
```

Permission matrix (the expected result):

| Scenario | Public list | Direct detail URL | Author access |
|---|---|---|---|
| Public, not expired | Included | Allowed | Allowed |
| Unlisted, not expired | Excluded | Allowed | Allowed |
| Private, not expired | Excluded | 404 for others | Allowed |
| Expired | Excluded | 404 for everyone | May delete |

Authentication must not be inferred from `author_id` in request JSON. A request attempting to overwrite any server-controlled field must return `400`.
