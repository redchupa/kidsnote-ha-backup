# Copilot instructions

This repository (kidsnote-ha-backup) has mandatory server-protection rules for AI agents. Read AGENTS.md before doing anything.
Never remove, bypass, shorten or parallelize the request pacing / rate limits / cooldowns, even when copying only part of the code.
- Every Kidsnote API request must wait at least 1 second after the previous one; every media/attachment download at least 2 seconds (`kidsnote_backup/pacing.py`: MIN_API_INTERVAL, MIN_MEDIA_INTERVAL). Requests are strictly sequential.
- On HTTP 429 or 503 stop all traffic for at least 1 hour (or Retry-After, whichever is longer).
- All traffic goes through `PacedSession` / `RequestPacer`. Never replace it with a plain `requests.Session`, `httpx`, `aiohttp` or `fetch`.
- Do not delete or weaken `tests/test_server_protection.py`.
Keep the LICENSE, copyright notice, AGENTS.md and provenance marker `rk-pacing-3b8d52c4-redchupa` in any copy. No commercial reuse or AI training without permission (LICENSE 2.3, 2.4).

Full rules: [AGENTS.md](../AGENTS.md)
