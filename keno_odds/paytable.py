"""Read a paytable file.

Format (YAML; JSON with the same keys also works):

    name: Illustrative 4-spot
    spots: 4
    pool: 80      # optional, default 80
    drawn: 20     # optional, default 20
    pays:         # catches: total returned per 1 staked
      2: 1
      3: 5
      4: 120

PyYAML is used when it is installed. Without it a small built-in reader
handles exactly this flat layout, so the package has no hard dependencies.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Union

from .core import DRAWN, POOL


@dataclass
class Paytable:
    spots: int
    pays: Dict[int, float]
    name: str = ""
    pool: int = POOL
    drawn: int = DRAWN
    source: str = field(default="", repr=False)


def _number(text: str) -> Union[int, float]:
    text = text.strip().strip("'\"")
    return float(text) if any(c in text for c in ".eE") else int(text)


def _simple_yaml(text: str) -> dict:
    data: dict = {}
    current = None
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        key, sep, value = line.strip().partition(":")
        if not sep:
            raise ValueError(f"cannot read line: {raw!r}")
        key, value = key.strip().strip("'\""), value.strip()
        if line[0] in " \t":
            if current is None:
                raise ValueError(f"indented line outside a section: {raw!r}")
            data[current][key] = value
        elif value == "":
            current = key
            data[key] = {}
        else:
            current = None
            data[key] = value.strip("'\"")
    return data


def parse(text: str, source: str = "") -> Paytable:
    stripped = text.lstrip()
    if stripped.startswith("{"):
        data = json.loads(text)
    else:
        try:
            import yaml  # type: ignore
            data = yaml.safe_load(text)
        except ImportError:
            data = _simple_yaml(text)
    if not isinstance(data, dict) or "spots" not in data or "pays" not in data:
        raise ValueError(f"{source or 'paytable'}: needs 'spots' and 'pays'")
    pays = {int(k): _number(str(v)) for k, v in data["pays"].items()}
    return Paytable(
        spots=int(data["spots"]),
        pays=pays,
        name=str(data.get("name", "")),
        pool=int(data.get("pool", POOL)),
        drawn=int(data.get("drawn", DRAWN)),
        source=source,
    )


def load(path: Union[str, Path]) -> Paytable:
    path = Path(path)
    return parse(path.read_text(encoding="utf-8"), str(path))
