# PasteVault — start here

1. Read `ASSIGNMENT.md` and `API_EXAMPLES.md`.
2. Create PostgreSQL database `pastevault_exam`; set variables from `starter/.env.example`.
3. `cd starter`, install `requirements.txt`, then run `python manage.py makemigrations pastes && python manage.py migrate`.
4. Start `python manage.py runserver 8000` and check `GET /health`.
5. Registration and token login are **implemented as an example**, not tasks to copy from another project. Confirm `POST /api/v1/auth/register` and `POST /api/v1/auth/login` work.
6. Run `python manage.py seed_pastevault_demo` to load demo users and public/unlisted/private samples.
7. Complete paste/comment endpoints and daily analytics according to the exam contract. `tests/test_visibility_policy.py` is intentionally red until that policy is implemented.
8. Use `client/pastevault.http` or `client/explore_api.py` to send real HTTP requests.

The starter has real relational models, auth, serializers, sample data, seed logic, HTTP client and tests. It intentionally omits the challenging access control, transaction handling, audit behavior and analytics implementation.

Security note: seed accounts and passwords are ONLY for local test databases.
