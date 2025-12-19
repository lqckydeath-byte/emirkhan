Setup
-----

This project can optionally connect to a PostgreSQL database named `Raze n' Hook`.

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Configure DB credentials via environment variables (recommended) or edit `db.py`:
- `RAZE_DB_HOST` (default: localhost)
- `RAZE_DB_PORT` (default: 5432)
- `RAZE_DB_NAME` (default: "Raze n' Hook")
- `RAZE_DB_USER` (default: postgres)
- `RAZE_DB_PASSWORD` (default: postgres)

3. Start the game:

```bash
python menu.py
```

Behavior
--------
- When available, the game will read characters from the `characters` table and use them in the character select screen.
- When a battle finishes, the game will attempt to insert a record into `battles` and create `statistics` rows.
- Achievement progress rows are created (if missing) for the battle via `achievement_progress` table.

If the database or driver is not available, the game will continue to run without DB features.
