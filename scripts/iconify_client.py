"""
Iconify Client v1.0 — Pure SVG icon search & export.
Zero deps, stdlib only. No matplotlib, no svg.path, no PNG.

API: https://api.iconify.design/
"""

import os
import re
import json
import time
import urllib.request
import urllib.error
import urllib.parse
from typing import Optional, Dict, List

_ICONIFY_API = "https://api.iconify.design"
_CACHE_DIR = os.environ.get("ICONIFY_CACHE_DIR",
    os.path.join(os.path.expanduser("~"), ".iconify", "cache"))
_USER_AGENT = "IconifyClient/1.0"
_TIMEOUT = 15


class IconifyClient:
    """Iconify API client — search, fetch SVG, manage cache."""

    def __init__(self, cache_dir: str = None, timeout: int = _TIMEOUT):
        self.cache_dir = cache_dir or _CACHE_DIR
        self.timeout = timeout
        os.makedirs(self.cache_dir, exist_ok=True)
        self._collections_cache = None

    # ── Search ────────────────────────────────

    def search(self, query: str, limit: int = 50,
               prefix: str = None) -> List[Dict]:
        """Search icons. Returns [{prefix, name, full_name, collection_name}]."""
        params = f"query={urllib.parse.quote(query)}&limit={min(limit, 999)}"
        if prefix:
            params += f"&prefix={prefix}"
        data = self._get_json(f"{_ICONIFY_API}/search?{params}")
        if not data or "icons" not in data:
            return []
        cols = data.get("collections", {})
        results = []
        for full in data["icons"]:
            if ":" in full:
                p, n = full.split(":", 1)
            else:
                p, n = "", full
            c = cols.get(p, {})
            results.append({"prefix": p, "name": n, "full_name": full,
                           "collection_name": c.get("name", p),
                           "collection_total": c.get("total", 0)})
        return results

    # ── Collections ────────────────────────────

    def list_collections(self) -> List[Dict]:
        """List all icon sets. [{prefix, name, total, author, license, ...}]."""
        if self._collections_cache:
            return self._collections_cache
        data = self._get_json(f"{_ICONIFY_API}/collections")
        if not data:
            return []
        result = []
        for pfx, meta in sorted(data.items()):
            result.append({
                "prefix": pfx,
                "name": meta.get("name", pfx),
                "total": meta.get("total", 0),
                "version": meta.get("version", ""),
                "author": (meta.get("author", {}) or {}).get("name", ""),
                "license": (meta.get("license", {}) or {}).get("title", ""),
                "category": meta.get("category", ""),
                "height": meta.get("height", 24),
                "samples": meta.get("samples", []),
            })
        self._collections_cache = result
        return result

    def get_collection(self, prefix: str) -> Optional[Dict]:
        for c in self.list_collections():
            if c["prefix"] == prefix:
                return c
        return None

    # ── Fetch SVG ──────────────────────────────

    def fetch_svg(self, name: str, color: str = None,
                  width: int = None, height: int = None) -> Optional[str]:
        """Get SVG string. 'lucide:home' or bare 'home' (defaults lucide)."""
        if ":" not in name:
            name = f"lucide:{name}"
        prefix, icon_id = name.split(":", 1)

        svg = self._cache_read(name)
        if not svg:
            svg = self._get_text(f"{_ICONIFY_API}/{prefix}/{icon_id}.svg")
            if svg:
                self._cache_write(name, svg)
        if not svg:
            return None

        if color:
            svg = svg.replace("currentColor", color)
            if 'stroke="currentColor"' in svg:
                svg = svg.replace('stroke="currentColor"', f'stroke="{color}"')

        if width or height:
            w = width or height or 24
            h = height or width or 24
            svg = re.sub(r'width="[^"]*"', f'width="{w}"', svg, count=1)
            svg = re.sub(r'height="[^"]*"', f'height="{h}"', svg, count=1)

        return svg

    def save_svg(self, name: str, output_path: str, color: str = None,
                 width: int = None, height: int = None) -> bool:
        """Fetch + save SVG to file. Returns True on success."""
        svg = self.fetch_svg(name, color=color, width=width, height=height)
        if not svg:
            return False
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(svg)
        return True

    def save_batch(self, icons: List[str], output_dir: str,
                   color: str = None, width: int = None,
                   height: int = None) -> Dict[str, bool]:
        """Batch save. Returns {icon_name: success}."""
        os.makedirs(output_dir, exist_ok=True)
        results = {}
        for name in icons:
            safe = name.replace(":", "_").replace("/", "_")
            path = os.path.join(output_dir, f"{safe}.svg")
            results[name] = self.save_svg(name, path, color, width, height)
        return results

    # ── Cache ──────────────────────────────────

    def cache_stats(self) -> Dict:
        """{count, dir, size_kb}."""
        if not os.path.isdir(self.cache_dir):
            return {"count": 0, "dir": self.cache_dir, "size_kb": 0}
        files = [f for f in os.listdir(self.cache_dir) if f.endswith(".svg")]
        size = sum(os.path.getsize(os.path.join(self.cache_dir, f)) for f in files)
        return {"count": len(files), "dir": self.cache_dir,
                "size_kb": round(size / 1024, 1)}

    def cache_clear(self) -> int:
        """Clear cache. Returns removed count."""
        if not os.path.isdir(self.cache_dir):
            return 0
        n = 0
        for f in os.listdir(self.cache_dir):
            if f.endswith(".svg"):
                os.remove(os.path.join(self.cache_dir, f)); n += 1
        return n

    # ── Internal ───────────────────────────────

    def _cache_path(self, name: str) -> str:
        return os.path.join(self.cache_dir,
            name.replace(":", "_").replace("/", "_") + ".svg")

    def _cache_read(self, name: str) -> Optional[str]:
        p = self._cache_path(name)
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                return f.read()
        return None

    def _cache_write(self, name: str, svg: str):
        with open(self._cache_path(name), "w", encoding="utf-8") as f:
            f.write(svg)

    def _get_json(self, url: str) -> Optional[Dict]:
        t = self._get_text(url)
        try:
            return json.loads(t) if t else None
        except json.JSONDecodeError:
            return None

    def _get_text(self, url: str) -> Optional[str]:
        for attempt in range(2):
            try:
                req = urllib.request.Request(url,
                    headers={"User-Agent": _USER_AGENT})
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    cs = r.headers.get_content_charset() or "utf-8"
                    return r.read().decode(cs, errors="replace")
            except (urllib.error.URLError, urllib.error.HTTPError,
                    OSError, TimeoutError):
                if attempt == 0:
                    time.sleep(0.5)
        return None
