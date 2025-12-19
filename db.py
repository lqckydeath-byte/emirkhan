import os
import datetime
try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
except Exception:
    psycopg2 = None

# Database configuration — trust-аутентификация (пароль не нужен)
DB_CONFIG = {
    'host': os.environ.get('RAZE_DB_HOST', 'localhost'),
    'port': int(os.environ.get('RAZE_DB_PORT', 5432)),
    'dbname': os.environ.get('RAZE_DB_NAME', "Raze n' Hook"),
    'user': os.environ.get('RAZE_DB_USER', 'postgres'),
    'password': ''  # пустой, так как trust
}

def _connect():
    if psycopg2 is None:
        raise RuntimeError('psycopg2 not installed')
    return psycopg2.connect(cursor_factory=RealDictCursor, **DB_CONFIG)

def test_connection():
    """Простая проверка подключения к БД"""
    try:
        conn = _connect()
        cur = conn.cursor()
        cur.execute('SELECT 1;')
        print("Подключение успешно:", cur.fetchone())
        cur.close()
        conn.close()
    except Exception as e:
        print("Ошибка подключения:", e)

def get_characters():
    """Return list of characters from DB as dicts [{'id':..,'name':..}, ...]."""
    try:
        conn = _connect()
        cur = conn.cursor()
        cur.execute('SELECT id, name FROM characters ORDER BY id')
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
    except Exception:
        return []

def get_character_by_name(name):
    try:
        conn = _connect()
        cur = conn.cursor()
        cur.execute('SELECT id, name FROM characters WHERE name = %s LIMIT 1', (name,))
        row = cur.fetchone()
        cur.close()
        conn.close()
        return row
    except Exception:
        return None

def log_battle(char1_name, char2_name, winner_name, duration_seconds, created_at=None):
    """Insert a battle, statistics rows and return battle id. Returns None on failure."""
    try:
        c1 = get_character_by_name(char1_name)
        c2 = get_character_by_name(char2_name)
        w = get_character_by_name(winner_name) if winner_name else None
        if not c1 or not c2:
            return None
        created_at = created_at or datetime.datetime.utcnow()
        conn = _connect()
        cur = conn.cursor()
        cur.execute(
            'INSERT INTO battles (character1_id, character2_id, winner_character_id, duration_seconds, created_at) VALUES (%s,%s,%s,%s,%s) RETURNING id',
            (c1['id'], c2['id'], w['id'] if w else None, int(duration_seconds), created_at)
        )
        battle_id = cur.fetchone()['id']
        # Insert statistics rows for both participants
        cur.execute('INSERT INTO statistics (battle_id, character_id) VALUES (%s,%s)', (battle_id, c1['id']))
        cur.execute('INSERT INTO statistics (battle_id, character_id) VALUES (%s,%s)', (battle_id, c2['id']))
        conn.commit()
        cur.close()
        conn.close()
        # Ensure achievement progress entries exist for these characters
        try:
            ensure_achievement_progress_for_characters([c1['id'], c2['id']])
            # Recompute progress for involved characters
            for cid in (c1['id'], c2['id']):
                recompute_progress_for_character(cid)
        except Exception:
            pass
        return battle_id
    except Exception as e:
        try:
            print('db.log_battle error:', e)
        except Exception:
            pass
        return None

def ensure_achievement_progress_for_characters(character_ids):
    """Create achievement_progress rows for existing achievements if missing (initial values)."""
    try:
        conn = _connect()
        cur = conn.cursor()
        # Fetch achievements
        cur.execute('SELECT id FROM achievements')
        achs = [r['id'] for r in cur.fetchall()]
        for ach_id in achs:
            for cid in character_ids:
                # Check exists
                cur.execute('SELECT id FROM achievement_progress WHERE achievement_id=%s AND character_id=%s', (ach_id, cid))
                if cur.fetchone() is None:
                    cur.execute(
                        'INSERT INTO achievement_progress (achievement_id, character_id, current_value, is_unlocked, unlocked_at) VALUES (%s,%s,%s,%s,%s)',
                        (ach_id, cid, 0, False, None)
                    )
        conn.commit()
        cur.close()
        conn.close()
    except Exception:
        pass

def recompute_progress_for_character(character_id):
    """Recompute achievement progress for one character based on current DB state."""
    try:
        conn = _connect()
        cur = conn.cursor()
        # counts
        cur.execute('SELECT COUNT(*) as cnt FROM statistics WHERE character_id = %s', (character_id,))
        matches = int(cur.fetchone()['cnt'])
        cur.execute('SELECT COUNT(*) as cnt FROM battles WHERE winner_character_id = %s', (character_id,))
        wins = int(cur.fetchone()['cnt'])

        # Fetch achievements with condition
        cur.execute('SELECT id, condition FROM achievements')
        achs = cur.fetchall()
        now = datetime.datetime.utcnow()
        for a in achs:
            aid = a['id']
            cond = a.get('condition') or ''
            # parse threshold
            import re
            m = re.search(r"(\d+)", cond)
            thresh = int(m.group(1)) if m else None
            # determine metric
            metric = 'matches'
            lc = cond.lower()
            if 'win' in lc:
                metric = 'wins'

            if thresh is None:
                continue

            current_value = matches if metric == 'matches' else wins
            is_unlocked = current_value >= thresh

            # Ensure progress row exists
            cur.execute('SELECT id, is_unlocked FROM achievement_progress WHERE achievement_id=%s AND character_id=%s', (aid, character_id))
            row = cur.fetchone()
            if row is None:
                # insert
                cur.execute('INSERT INTO achievement_progress (achievement_id, character_id, current_value, is_unlocked, unlocked_at) VALUES (%s,%s,%s,%s,%s)', (aid, character_id, current_value, is_unlocked, now if is_unlocked else None))
            else:
                # update
                if is_unlocked and not row.get('is_unlocked'):
                    cur.execute('UPDATE achievement_progress SET current_value=%s, is_unlocked=%s, unlocked_at=%s WHERE id=%s', (current_value, True, now, row['id']))
                elif not is_unlocked and row.get('is_unlocked'):
                    cur.execute('UPDATE achievement_progress SET current_value=%s, is_unlocked=%s, unlocked_at=%s WHERE id=%s', (current_value, False, None, row['id']))
                else:
                    cur.execute('UPDATE achievement_progress SET current_value=%s WHERE id=%s', (current_value, row['id']))

        conn.commit()
        cur.close()
        conn.close()
    except Exception:
        pass

def recompute_all_progress():
    try:
        conn = _connect()
        cur = conn.cursor()
        cur.execute('SELECT id FROM characters')
        chars = [r['id'] for r in cur.fetchall()]
        cur.close()
        conn.close()
        for cid in chars:
            recompute_progress_for_character(cid)
    except Exception:
        pass

def reset_all_achievement_progress():
    try:
        conn = _connect()
        cur = conn.cursor()
        cur.execute('UPDATE achievement_progress SET current_value=0, is_unlocked=FALSE, unlocked_at=NULL')
        conn.commit()
        cur.close()
        conn.close()
    except Exception:
        pass
