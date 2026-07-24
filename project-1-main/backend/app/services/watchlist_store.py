"""In-memory watchlist store.

The rest of this backend runs entirely on in-memory fixture data (see
app/data/fixtures.py) rather than the Postgres database declared in
docker-compose.yml -- this store follows the same pattern for consistency.
It resets on process restart, which is expected for a demo/fixture-backed
deployment; swap this module for a real table-backed repository if/when the
app is wired to persistent storage.
"""

from app.data.fixtures import sample_symbols

_watchlist: set[str] = {symbol.ticker for symbol in sample_symbols()}


def get_watchlist_symbols() -> set[str]:
    return set(_watchlist)


def add_symbol(symbol: str) -> set[str]:
    _watchlist.add(symbol.upper())
    return get_watchlist_symbols()


def remove_symbol(symbol: str) -> set[str]:
    _watchlist.discard(symbol.upper())
    return get_watchlist_symbols()
