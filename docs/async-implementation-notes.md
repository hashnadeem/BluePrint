# Async Implementation Notes (Requirement 7)

## Implementation Approach

The async version of the report-generation feature (and task CRUD) lives alongside
the sync version rather than replacing it — routes are mounted under `/api/async/...`
so both can be compared side-by-side in the same running app.

Three layers had to change to go from sync to async:

1. **Database layer**: a second engine (`app/database/async_db.py`) using
   `create_async_engine` with the `aiosqlite` driver (SQLite's async driver;
   Postgres in production would use `asyncpg`). A separate `get_async_db()`
   dependency yields an `AsyncSession` instead of a plain `Session`.
2. **Service layer**: `async_task_service.py` and `async_report_service.py` use
   `select(...)` + `await db.execute(...)` instead of `db.query(...)`, and
   `await db.commit()` / `await db.refresh()` instead of the sync equivalents.
   `time.sleep()` became `asyncio.sleep()`, which yields control back to the
   event loop instead of blocking the whole process.
3. **Route layer**: handlers are declared `async def` and every service call is
   `await`ed. FastAPI detects `async def` and runs the coroutine directly on the
   event loop, instead of dispatching it to a worker thread the way it does for
   plain `def` (sync) handlers.

## Challenges Encountered

- **Lazy-loading pitfalls**: SQLAlchemy's default lazy relationship loading
  (e.g. accessing `task.tags` after the session context ends) does not work in
  async code the way it does in sync code — it raises `MissingGreenlet` errors
  because there's no implicit blocking I/O allowed. The fix was to eagerly load
  relationships with `selectinload(Task.tags)` in the query itself, rather than
  relying on attribute access to trigger a lazy DB hit later.
- **Mixed sync/async DB files**: for this assessment both engines point at the
  same SQLite file so data created via the sync endpoints is visible to the async
  ones. In production you'd typically pick one driver style per service, not mix
  them — this project keeps both only to demonstrate the pattern side-by-side.
- **Pagination**: SQLAlchemy's sync `.count()` shortcut isn't available the same
  way on async queries; counting required re-executing the query and measuring
  the result set (acceptable for this dataset size, but a real high-traffic
  system would use a dedicated `select(func.count())` query instead).

## Observed Differences (Sync vs Async)

- **Throughput under concurrent load**: the sync report endpoint blocks its
  worker thread for the full duration of the aggregation (`time.sleep` per
  item). The async endpoint's `asyncio.sleep` yields back to the event loop
  between iterations, so *other* concurrent requests can still be served by
  FastAPI while one async report is "in progress" — this becomes visible under
  concurrent load testing (e.g. many simultaneous requests to
  `/api/async/projects/1/report` vs `/api/projects/1/report`), where the async
  version keeps handling new requests while others are mid-generation, and the
  sync version's threadpool is limited by its worker count.
- **Code shape**: the async version isn't meaningfully harder to read once
  `await` is added consistently — the real complexity cost was almost entirely
  in relationship-loading strategy (eager vs lazy), not in the async syntax
  itself.
- **Single-request latency**: for a single request in isolation, sync and async
  versions took essentially the same wall-clock time in testing — async's
  benefit is about concurrent request handling, not making any individual
  request faster.
