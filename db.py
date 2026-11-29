import os

from psycopg_pool import ConnectionPool

_pool = None


def _conninfo():
    return (
        f"host={os.environ.get('DB_HOST', 'localhost')} "
        f"port={os.environ.get('DB_PORT', '5432')} "
        f"user={os.environ.get('DB_USER', '')} "
        f"password={os.environ.get('DB_PASSWORD', '')} "
        f"dbname={os.environ.get('DB_NAME', '')} "
        "connect_timeout=5"
    )


def get_pool():
    """Create the connection pool on first use, so the app can start
    (and answer /healthz) even when the database is not reachable yet."""
    global _pool
    if _pool is None:
        _pool = ConnectionPool(conninfo=_conninfo(), min_size=0, max_size=5, open=True)
    return _pool
