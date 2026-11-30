"""Normalize optional rich heartbeat bodies (Minecraft agents → THRUM)."""

from __future__ import annotations

from typing import Any


MAX_PLAYERS = 200
MAX_NAME = 32
MAX_SERVER = 64
MAX_MESSAGE = 200


def normalize_heartbeat_payload(raw: dict[str, Any] | None) -> tuple[str, dict[str, Any] | None]:
    """Return (message, snapshot) for storage.

    Accepts classic `{status, message}` and Omnix/Livera-style node heartbeats:
    online, playerCount, maxPlayers, players[], avgPingMs, regionCode, …
    """
    if not raw:
        return "", None

    status_val = raw.get("status", "ok")
    if status_val not in (None, "ok", "up"):
        raise ValueError("status must be ok")

    message = str(raw.get("message") or raw.get("statusMessage") or "")[:MAX_MESSAGE]

    players_in = raw.get("players")
    players: list[dict[str, Any]] = []
    if isinstance(players_in, list):
        for item in players_in[:MAX_PLAYERS]:
            if isinstance(item, str):
                name = item.strip()[:MAX_NAME]
                if name:
                    players.append({"name": name})
                continue
            if not isinstance(item, dict):
                continue
            name = str(item.get("name") or item.get("username") or "").strip()[:MAX_NAME]
            if not name:
                continue
            row: dict[str, Any] = {"name": name}
            ping = item.get("ping")
            if ping is not None:
                try:
                    row["ping"] = int(ping)
                except (TypeError, ValueError):
                    pass
            uuid = item.get("uuid")
            if uuid:
                row["uuid"] = str(uuid)[:36]
            server = item.get("server")
            if server:
                row["server"] = str(server)[:MAX_SERVER]
            players.append(row)

    online = raw.get("online")
    if online is None:
        online = True
    else:
        online = bool(online)

    def _int(key: str, default: int | None = None) -> int | None:
        val = raw.get(key)
        if val is None:
            return default
        try:
            return int(val)
        except (TypeError, ValueError):
            return default

    player_count = _int("playerCount", _int("playersOnline"))
    if player_count is None:
        player_count = len(players)
    max_players = _int("maxPlayers", _int("playersMax"))
    avg_ping = _int("avgPingMs")

    # Pure liveness beat with no game fields → don't store empty snapshot.
    has_game = any(
        [
            players,
            raw.get("playerCount") is not None,
            raw.get("playersOnline") is not None,
            raw.get("maxPlayers") is not None,
            raw.get("velocityServerName"),
            raw.get("regionCode"),
            raw.get("nodeType"),
        ]
    )
    if not has_game and not message:
        return "", None

    if not message and player_count is not None:
        message = f"{player_count} players online"[:MAX_MESSAGE]

    snapshot: dict[str, Any] = {
        "online": online,
        "playerCount": player_count,
        "maxPlayers": max_players,
        "players": players,
        "source": "agent",
    }
    if avg_ping is not None:
        snapshot["avgPingMs"] = avg_ping
    for key in ("velocityServerName", "regionCode", "nodeType", "statusMessage"):
        val = raw.get(key)
        if val is not None and str(val).strip():
            snapshot[key] = str(val).strip()[:120]
    if message:
        snapshot["message"] = message

    return message, snapshot
