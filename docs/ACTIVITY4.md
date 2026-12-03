# Project Activity 4 — Automated Software Testing and Deployment

## Scope and implementation

The existing Lab 4.9.2-derived route planner is retained. The new feature is saved routes: view a historical trip summary, reuse the endpoints/mode/units for a fresh calculation, or delete the record. The local JSON store validates records and writes atomically; corrupted data is not silently overwritten. No credentials or saved locations are included in the repository. The original terminal application and routing service were not changed.

## Verified in the development environment

- Baseline: 22 existing tests passed before edits.
- Updated: 32 tests passed (22 original + 10 saved-route tests).
- Python compilation passed for mapquest.py, mapquest_gui.py, routing_service.py and saved_routes.py.
- See `evidence/activity4-local-tests.txt` for the actual test runner output.
- Automated tests use fixtures and temporary files, not live API requests.
- GUI dependencies were not available in the test environment; interactive desktop behavior is pending local verification.

## CI/CD design

GitHub Actions triggers on push and pull request. The `test` job installs dependencies, compiles Python and runs all automated tests. The `package` job depends on `test` and runs on successful pushes, delivering a source ZIP via Actions artifacts. This is continuous delivery, not deployment to a hosted service. PRs are tested before merge; automatic merge protection requires enabling required status checks in the repository settings if available. The remote run is pending.

## Acceptance checklist (run before recording)

1. Install requirements in the existing Python environment; run `python -m unittest discover -s tests -v`.
2. Start the GUI (`python mapquest_gui.py`); choose car and kilometers; select and confirm a start and destination; calculate a route.
3. Click Save. Open Saved and verify the summary and UTC timestamp. Close and reopen the application; verify the same route remains.
4. Use Reuse locations; verify mode, units and endpoints; click Find route for a fresh estimate. Delete the stored record and confirm it no longer appears.
5. Push a feature branch, open a PR, verify checks, and merge after review. Confirm the main push run shows green test and package jobs; download the artifact.
6. If demonstrating failure, create a temporary branch containing a deliberately failing test (never merge it). Push, verify test failure and skipped package, then delete the temporary branch. Do not claim this has occurred until verified.
7. Preserve screenshots of GUI save/reopen, local tests, GitHub changes/PR, Actions success and artifact; capture failed pipeline if demonstrated.

## Evidence status

Local test evidence is available. No remote CI result, merge, live routing or interactive GUI result has yet been verified. Team members should confirm their real roles, contributions, and reflections before submission.
