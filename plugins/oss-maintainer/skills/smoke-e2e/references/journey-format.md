# Journey format

`.maintainer/smoke/journey.md` belongs to the repository: its endpoints, fixtures, pages and quirks.

```markdown
# Smoke journey

## Health
- GET <api_url>/health → 200

## Phase 1: API

### Step: create item
request: POST /api/items {"name": "Smoke test"}
expect: 200; body.id present
save: item_id

### Step: wait for processing
request: GET /api/items/<item_id>
expect: status == completed
timeout: 5m

## Phase 2: UI
- <frontend_url>/items lists "Smoke test"; the console has no errors

## Cleanup
- DELETE /api/items/<item_id> → 200; GET returns 404 afterwards

## Quirks
- Processing can take minutes on a cold start.
```

- `expect` is something a check can answer: a status, a field, a value, a count.
- `<name>` refers to a URL in the profile or to a value saved earlier.
- `timeout` defaults to `[smoke].step_timeout`.
- Fixture files live in the repository, at a path the step names. Without the file, the step is `not-run`.
- The caller may skip a phase. The mandatory surfaces still decide the verdict.
