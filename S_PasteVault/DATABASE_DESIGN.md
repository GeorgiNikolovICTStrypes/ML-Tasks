# PasteVault — database and source concepts

**Actual source adaptation:** The original Java `MyPaste`, `Comment`, `User` entities and `MyPasteService` / `CommentService` / controllers motivated this Django `Paste`, `Comment`, user account and service layer. In particular, a missing author check and globally visible read endpoints in the supplied Java project must NOT be treated as secure behavior to preserve.

**Provided schema:** `Paste` → author (Django user), `Comment` → paste and author, `AuditEvent` → immutable UUID snapshot and actor, `CommentCreationEvent` → minimal durable metadata. The latter is needed because the contract counts creation activity even after hard deletion.

**Candidate decisions:** implement relational integrity and indexes for access patterns; normalize repeated data; justify whether audit events should be immutable; add any CHECK constraints you deem necessary; decide how to prevent inconsistent writes when a paste disappears mid-request; protect time-dependent visibility without leaking expired records.

**Data-driven investigation:** `seed_pastevault_demo` provides public, unlisted and private records. Tests should cover N+1 queries on list endpoints, authorization across users, updates of forbidden fields, and audit rollback.
