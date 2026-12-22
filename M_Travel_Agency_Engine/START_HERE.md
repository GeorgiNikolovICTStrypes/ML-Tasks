# Travel Agency Engine — start here

1. Study `ASSIGNMENT.md`, then open `reference/Travel agency - OpenAPI definition.html`.
2. The exact original frontend is in `reference/frontend.zip` and is **not** an optional example. Do not modify it.
3. Set up the PostgreSQL database `travel_exam`, install the starter requirements, migrate, run `python manage.py runserver 8080`.
4. The starter provides real relational models plus the **Location CRUD endpoints as a complete, working example**. Holiday, Reservation and route optimization remain your work.
5. Run the included Python `client/contract_probe.py` to test the original Location contract. Read `REQUEST_RESPONSE_EXAMPLES.md` for DTO shapes.
6. Run the supplied frontend (`npm install`, `npm run dev`) and prove compatibility without editing it.
7. Import `data/transfer_costs.csv` into the unique directed `TransferCost` records as part of your implementation.

Do not replace the list response with DRF's pagination format; the original frontend needs JSON arrays. `PUT` endpoints carry the ID in the body.
