"""Count root SessionStart compact events and restore the count on resume."""
import json
import os
from pathlib import Path
import sqlite3
import sys


def main():
    event = json.load(sys.stdin)
    source = event.get("source")
    session = event.get("session_id")
    if (event.get("hook_event_name") != "SessionStart" or event.get("agent_id")
            or not session or source not in {"compact", "resume", "fork", "clear"}):
        return
    os.umask(0o077)
    count = 0
    if source in {"compact", "resume"}:
        with sqlite3.connect(Path(__file__).with_name("counts.sqlite3"), timeout=3) as db:
            db.execute("CREATE TABLE IF NOT EXISTS counts (session TEXT PRIMARY KEY, n INTEGER NOT NULL)")
            if source == "compact":
                db.execute("INSERT INTO counts VALUES (?,1) ON CONFLICT(session) DO UPDATE SET n=n+1", (session,))
            row = db.execute("SELECT n FROM counts WHERE session=?", (session,)).fetchone()
            count = row[0] if row else 0
    signature = f"`[ Cognita ✦ C{count} ]`" if count > 0 else "`[ Cognita ✦ ]`"
    message = f"Session compaction count: {count}. Where the global signature applies, use exactly {signature}"
    if source in {"compact", "resume"}:
        message = ('After compaction or resumption, recover the active objective, latest corrections, outstanding acceptance criteria, constraints, decisions and rejected approaches. Recheck relevant instructions and reconcile the summary with current files, existing user edits, active agent assignments and verification results as needed. Continue from the next incomplete step. Resolve gaps from available evidence before asking the user. Keep recovery proportional and avoid repeating completed work.' + " " + message)
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": message}}))


if __name__ == "__main__":
    main()
