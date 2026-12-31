"""Photo folder helpers. Pure Python so they can be tested without Home Assistant."""
from __future__ import annotations

import os
import time
from urllib.parse import quote

from .const import IMAGE_EXTENSIONS

# kind -> sub folders below the integration's media directory
KIND_DIRS: dict[str, tuple[str, ...]] = {
    "frame": ("photos",),
    "background": ("photos", "background"),
    "car": ("car",),
}


def kind_dir(media_dir: str, kind: str) -> str | None:
    parts = KIND_DIRS.get(kind)
    return os.path.join(media_dir, *parts) if parts else None


# The listing is asked for on every page load of every tablet, so remember it until a photo folder changes
# (adding, removing or renaming a file changes the folder's modified time). A change made within the last
# couple of seconds can share a timestamp with the previous one (file systems have a coarse clock), so a
# listing is only remembered once every folder has been unchanged for longer than that.
_LIST_CACHE: dict[str, tuple[tuple, dict[str, list[str]]]] = {}
_SETTLE_NS = 2_000_000_000


def _folder_signature(media_dir: str) -> tuple:
    sig = []
    for kind in KIND_DIRS:
        try:
            sig.append(os.stat(kind_dir(media_dir, kind)).st_mtime_ns)
        except (OSError, TypeError):
            sig.append(None)
    return tuple(sig)


def _signature_is_settled(sig: tuple) -> bool:
    now = time.time_ns()
    return None not in sig and all(now - m > _SETTLE_NS for m in sig)


def list_images(media_dir: str) -> dict[str, list[str]]:
    """Return {kind: [file names]} for every supported image, sorted case-insensitively."""
    sig = _folder_signature(media_dir)
    cached = _LIST_CACHE.get(media_dir)
    if cached and cached[0] == sig and _signature_is_settled(sig):
        return {k: list(v) for k, v in cached[1].items()}
    result: dict[str, list[str]] = {}
    for kind in KIND_DIRS:
        directory = kind_dir(media_dir, kind)
        try:
            names = sorted(os.listdir(directory), key=str.lower)
        except (OSError, TypeError):
            names = []
        result[kind] = [n for n in names if resolve_photo(media_dir, kind, n)]
    if _signature_is_settled(sig):
        _LIST_CACHE[media_dir] = (sig, {k: list(v) for k, v in result.items()})
    else:
        _LIST_CACHE.pop(media_dir, None)
    return result


def resolve_photo(media_dir: str, kind: str, filename: str) -> str | None:
    """Return the absolute path of a photo, or None if the request is not a plain image file
    inside the right folder (guards against path traversal)."""
    directory = kind_dir(media_dir, kind)
    if directory is None or not filename:
        return None
    if filename != os.path.basename(filename) or filename.startswith(".") or "\\" in filename or "\x00" in filename:
        return None
    # Control characters and names that are not valid text (for example from an old zip) cannot be put in a link. One such
    # file used to make every dashboard fail to start.
    if any(ord(c) < 32 or ord(c) == 127 or 0xD800 <= ord(c) <= 0xDFFF for c in filename):
        return None
    if not filename.lower().endswith(IMAGE_EXTENSIONS):
        return None
    full = os.path.realpath(os.path.join(directory, filename))
    if os.path.dirname(full) != os.path.realpath(directory) or not os.path.isfile(full):
        return None
    return full


def encode_signed_url(signed: str) -> str:
    """Re-encode the path part of a link from Home Assistant's async_sign_path.

    async_sign_path returns the path decoded, so a photo called "a#1.jpg" would come back as ".../a#1.jpg?authSig=...".
    A browser treats everything after "#" as a fragment and sends the request without the signature, which Home Assistant
    rejects as a failed login (and counts toward its IP ban). Home Assistant checks the signature against the decoded path
    of the request, so encoding the path again keeps the signature valid.
    """
    # Split at the LAST "?": the name itself may contain one, the signature (a JWT) never does
    path, sep, query = signed.rpartition("?")
    if not sep:
        return quote(signed)
    return quote(path) + sep + query
