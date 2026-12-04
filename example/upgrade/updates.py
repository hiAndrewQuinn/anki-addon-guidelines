"""Read release metadata. Installation is always a separate user action."""

import json
from urllib.request import urlopen


SITE = "https://hiandrewquinn.github.io/anki-addon-guidelines/"
METADATA_URL = SITE + "downloads/tag-normalizer-update.json"
RELEASE_PAGE = SITE + "guides/upgrade-example.html#install-v2"
MAX_METADATA_BYTES = 16_384


def available_release(local, opener=urlopen):
    with opener(METADATA_URL, timeout=5) as response:
        payload = response.read(MAX_METADATA_BYTES + 1)
    if len(payload) > MAX_METADATA_BYTES:
        raise ValueError("Metadata limit exceeded")
    release = json.loads(payload)
    if not isinstance(release, dict):
        raise ValueError("Invalid metadata")
    version = release.get("version")
    if type(version) is not int or not 1 <= version <= 999:
        raise ValueError("Invalid version")
    return version if version > local else None
