# Simple API — heartbeat ingest

## Endpoint

```http
POST /api/v1/heartbeat/<monitor_uuid>/
Authorization: Bearer <api_key>
Content-Type: application/json
```

Also accepted: `X-Thrum-Key: <api_key>`.

Empty body is OK (liveness only).

## Minimal body

```json
{ "status": "ok", "message": "optional note" }
```

`status` must be `ok` or `up` (or omitted).

## Rich Minecraft / Omnix body

Agents (Omnix plugin) may send game snapshot fields. THRUM stores the latest as `last_payload` on the monitor (shown on monitor detail + public share pages).

```json
{
  "status": "ok",
  "online": true,
  "playerCount": 12,
  "maxPlayers": 500,
  "avgPingMs": 45,
  "velocityServerName": "Omnix",
  "regionCode": "india",
  "statusMessage": "12 players online",
  "message": "12 players online",
  "players": [
    { "name": "Steve", "ping": 30, "uuid": "…", "server": "lobby" }
  ]
}
```

Limits: body ≤ 64 KiB; up to 200 players; message ≤ 200 chars.

## Cloudflare

Call the **public HTTPS hostname** (orange-cloud). Do not POST to the origin IP from game servers unless you have a grey-cloud bypass. HTTP/1.1 clients with a normal User-Agent are recommended.
