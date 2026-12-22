# PasteVault

**Difficulty:** Foundational backend engineering  
**Project:** A secure text-sharing service  
**Technology:** Python 3.12+, Django, Django REST Framework, PostgreSQL

## The challenge

Build a REST API where registered users publish short text snippets, control who can read them, and comment on snippets they can access. A snippet may expire. The service must preserve a reliable activity history and expose daily activity statistics.

Your implementation must persist data in PostgreSQL. An in-memory collection or SQLite-only submission does not meet the requirements. You are not required to build a frontend.

## Data model

Design a relational schema with appropriate foreign keys, constraints, migrations and indexes. At minimum, the application must represent:

- **User:** use Django's authentication system or a compatible custom user model.
- **Paste:** UUID primary key; author; title (1–120 characters); content (1–20,000 characters); visibility (`PUBLIC`, `UNLISTED`, `PRIVATE`); `created_at`, `updated_at`, and nullable `expires_at`.
- **Comment:** identifier; paste; author; body (1–1,000 characters); creation time.
- **AuditEvent:** identifier; actor; paste identifier; action (`CREATED`, `UPDATED`, `DELETED`); timestamp. A deletion must not erase the audit history; preserve a snapshot of the paste UUID when necessary.

All datetimes are timezone-aware and stored in UTC. Clients exchange ISO 8601 values with an explicit timezone.

## REST API

All payloads are JSON. Use the endpoints exactly as shown, without a trailing slash requirement.

| Method | Endpoint | Access and purpose |
|---|---|---|
| POST | `/api/v1/auth/register` | Public registration |
| POST | `/api/v1/auth/login` | Public token issuance |
| POST | `/api/v1/pastes` | Authenticated creation |
| GET | `/api/v1/pastes` | List visible pastes; query parameters described below |
| GET | `/api/v1/pastes/{uuid}` | Read one paste |
| PATCH | `/api/v1/pastes/{uuid}` | Author-only modification |
| DELETE | `/api/v1/pastes/{uuid}` | Author-only deletion |
| GET | `/api/v1/pastes/{uuid}/comments` | Read comments if the paste is visible |
| POST | `/api/v1/pastes/{uuid}/comments` | Add a comment if authenticated and allowed to read |
| DELETE | `/api/v1/comments/{id}` | Comment author or paste author |
| GET | `/api/v1/analytics/daily?from=YYYY-MM-DD&to=YYYY-MM-DD` | Authenticated user's daily activity |

Choose either Django REST Framework token authentication or JWT, will it work with both? :) Document the selected scheme and include a working login example. Do not accept a user ID supplied in JSON as proof of identity.

## Visibility and expiration rules

- `PUBLIC` pastes are discoverable in the public list and readable by anyone.
- `UNLISTED` pastes are readable by their UUID but do not appear in the public list. An author may see their own unlisted pastes using `mine=true`.
- `PRIVATE` pastes are readable only by the author. For everyone else, return `404`, including when the UUID is known.
- A paste is expired when `expires_at <= current UTC time`. Expired pastes cannot be read, listed or commented on. Their authors may still delete them.
- An expiration timestamp supplied on creation must be in the future. The author may update the title, content, visibility and expiration time; never the ownership or server-managed timestamps.
- Invalid or extra attempts to change ownership (`author`, `author_id`, `created_at`, or `id`) must be rejected with `400`; do not silently change these fields.

## Filtering, database access and error responses

`GET /api/v1/pastes` supports `q` (case-insensitive substring of the title), `mine=true`, `page` and `page_size`. A `mine=true` request requires authentication and returns the author's **non-expired** pastes of all visibility types. Otherwise only public, non-expired pastes are listed. Results are ordered by `created_at DESC, id ASC` and returned as:

```json
{"count": 2, "page": 1, "results": [{"id": "...", "title": "..."}]}
```

`page` must be at least 1; `page_size` must be between 1 and 50. A page beyond the last page returns `results: []`. Provide the fields needed to identify each visible paste; do not leak private content through list serialization. Avoid N+1 SQL queries when including author information.

Use `201` for successful creation, `200` for retrieval or modification, `204` for deletion, `400` for invalid input, `401` when authentication is required, `403` for a forbidden change to a visible record, and `404` for missing or hidden records. Errors use `{ "code": "ERROR_CODE", "detail": "Explanation" }`.

## Audit history and atomicity

Every successfully created, updated or deleted paste must create **exactly one** matching `AuditEvent`. The data change and event must commit in the same database transaction. A failed operation must produce neither a partial update nor an audit event. Preserve audit records after deletion without retaining deleted paste content.

## Daily activity report

The daily endpoint accepts an inclusive UTC date range of at most 31 days. Return one entry for **every** date, including days with zero activity. Counts are for the authenticated user only:

```json
{
  "from": "2026-11-01", "to": "2026-11-03", "timezone": "UTC",
  "days": [
    {"date": "2026-11-01", "pastes_created": 2, "comments_created": 1},
    {"date": "2026-11-02", "pastes_created": 0, "comments_created": 0},
    {"date": "2026-11-03", "pastes_created": 1, "comments_created": 0}
  ]
}
```

Compute counts with SQL/Django ORM aggregation rather than loading the entire database and counting in Python. Deleted pastes still count toward creation history through their audit events. Deleted comments must also continue to count toward their original creation date: preserve minimal non-readable creation metadata or a separate creation event when removing the comment body. Explain the chosen approach. State your handling of timezone conversion in tests.

## Engineering tests

Provide automated tests that demonstrate at least: registration and authentication; private and unlisted access; expiration boundaries; forbidden ownership changes; invalid pagination; correct daily gaps; and successful versus failed audit writes. Test an attempted read of another user's private paste by its UUID. Use PostgreSQL for the database-sensitive tests.

## Submission

Submit source code, migrations, tests, `requirements.txt` or `pyproject.toml`, `.env.example` with **no secrets**, and a README with reproducible setup, test commands and sample HTTP requests. The included starter is deliberately incomplete: you must implement the database schema, serializers, permissions and business logic. You may reorganize the starter files without changing the specified API contract.

## Supplied practical materials

The `starter/` project contains Django models, Token authentication, serializers, a local data-seeding command, an HTTP client and sample tests. The authentication and sample data are provided as starting material; your assessed work is the paste/comment CRUD implementation, access rules, atomic audit history, pagination and daily SQL aggregation. Use `START_HERE.md` for setup and `API_EXAMPLES.md` for requests. The provided tests are examples, not exhaustive acceptance coverage.
