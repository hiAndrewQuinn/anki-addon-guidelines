"""Shared configuration compatibility rules for the two teaching releases."""

MAX_LIMIT = 1000
DEFAULT_LIMIT = 1000


def valid_limit(value):
    return type(value) is int and 1 <= value <= MAX_LIMIT


def migrate(settings):
    """Return v2 settings while retaining the legacy value needed by v1."""
    config = dict(settings)
    stored = config.get("preview")
    legacy = config.get("preview_limit")
    old_limit = legacy if valid_limit(legacy) else DEFAULT_LIMIT
    if isinstance(stored, dict) and type(stored.get("schema")) is int and stored["schema"] > 2:
        return config

    preview = dict(stored) if isinstance(stored, dict) else {}
    new_limit = preview.get("limit")
    mirrored = preview.get("mirrored_legacy", old_limit)
    # A v1 configuration edit after downgrade takes precedence on re-upgrade.
    limit = new_limit if valid_limit(new_limit) and old_limit == mirrored else old_limit
    preview.update(schema=2, limit=limit, mirrored_legacy=limit)
    config.update(preview=preview, preview_limit=limit)
    return config
