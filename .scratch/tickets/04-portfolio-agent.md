## What to build
Consolidate user investment holdings across a custom Bearer-authenticated API and Invertir Online (IOL REST/MCP), persisting portfolio snapshots to long-term memory and automatically falling back to the last known database snapshot if external APIs fail.

## Acceptance criteria
- [ ] Connectors implemented for custom Bearer token API (/positions) and Invertir Online (iol_client).
- [ ] portfolio_agent node consolidates positions and persists snapshot under ("user", user_id, "portfolio").
- [ ] Fallback mechanism activates upon network timeout/failure, loading prior snapshot and setting is_fallback: True with a timestamp warning.
- [ ] Unit tests in tests/test_portfolio_fallback.py verify live consolidation and simulated API failure fallback behavior.

## Blocked by
- #2

