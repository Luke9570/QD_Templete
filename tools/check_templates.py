"""Check this repository's file-based QD templates without making requests."""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path


INVALID = object()


def _unique_keys(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ValueError("non-finite JSON value")


def _load_json(path: Path, label: str, errors: list[str]) -> object:
    try:
        return json.loads(
            path.read_text(encoding="utf-8-sig"),
            object_pairs_hook=_unique_keys,
            parse_constant=_reject_constant,
        )
    except json.JSONDecodeError as exc:
        errors.append(f"{label}: invalid JSON at line {exc.lineno}, column {exc.colno}")
    except (OSError, UnicodeError):
        errors.append(f"{label}: cannot read a UTF-8 file")
    except ValueError:
        errors.append(f"{label}: duplicate keys or non-finite JSON values")
    return INVALID


def _valid_version(value: object) -> bool:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{8}", value):
        return False
    try:
        datetime.strptime(value, "%Y%m%d")
    except ValueError:
        return False
    return True


def _check_har(data: object, label: str, errors: list[str]) -> None:
    if data is INVALID:
        return
    if not isinstance(data, list) or not data:
        errors.append(f"{label}: expected a non-empty QD request list")
        return
    for position, step in enumerate(data, 1):
        location = f"{label}: step {position}"
        if not isinstance(step, dict) or not isinstance(step.get("request"), dict):
            errors.append(f"{location}: expected a request object")
            continue
        for field in ("method", "url"):
            value = step["request"].get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{location}: request.{field} must be a non-empty string")
        if "rule" in step and not isinstance(step["rule"], dict):
            errors.append(f"{location}: rule must be an object")


def check_repository(root: Path) -> tuple[list[str], int]:
    """Return diagnostic messages and HAR count; never print template contents."""
    root = root.resolve()
    template_dir = root / "templates"
    errors: list[str] = []
    files = sorted(
        path for path in template_dir.rglob("*")
        if path.is_file() and path.suffix.lower() == ".har"
    )
    for path in files:
        label = path.relative_to(root).as_posix()
        if not path.resolve().is_relative_to(template_dir):
            errors.append(f"{label}: template must stay inside templates/")
            continue
        _check_har(_load_json(path, label, errors), label, errors)

    index = _load_json(root / "tpls_history.json", "tpls_history.json", errors)
    if index is INVALID:
        return errors, len(files)
    if not isinstance(index, dict) or not isinstance(index.get("har"), dict):
        errors.append("tpls_history.json: expected an object with a har object")
        return errors, len(files)
    if not _valid_version(index.get("version")):
        errors.append("tpls_history.json: version must be a valid yyyymmdd date")

    referenced: set[Path] = set()
    for position, (name, entry) in enumerate(index["har"].items(), 1):
        label = f"tpls_history.json: entry {position}"
        if not isinstance(entry, dict):
            errors.append(f"{label}: expected an object")
            continue
        if not name.strip() or entry.get("name") != name:
            errors.append(f"{label}: name must match its non-empty index key")
        if not _valid_version(entry.get("version")):
            errors.append(f"{label}: version must be a valid yyyymmdd date")
        try:
            datetime.strptime(entry.get("date", ""), "%Y-%m-%d %H:%M:%S")
        except (ValueError, TypeError):
            errors.append(f"{label}: date must use YYYY-MM-DD HH:MM:SS")
        if entry.get("content") not in (None, ""):
            errors.append(f"{label}: use filename and omit inline content")

        filename = entry.get("filename")
        if not isinstance(filename, str) or not filename.strip():
            errors.append(f"{label}: filename must be a non-empty relative path")
            continue
        relative = Path(filename)
        path = (root / relative).resolve()
        if (
            relative.is_absolute()
            or "\\" in filename
            or ".." in relative.parts
            or not path.is_relative_to(template_dir)
            or path.suffix.lower() != ".har"
        ):
            errors.append(f"{label}: filename must point inside templates/ using /")
            continue
        referenced.add(path)
        if not path.is_file():
            errors.append(f"{label}: referenced HAR file does not exist")

    for path in files:
        if path.resolve() not in referenced:
            errors.append(f"{path.relative_to(root).as_posix()}: missing index entry")
    return errors, len(files)


def main() -> int:
    errors, count = check_repository(Path(__file__).resolve().parents[1])
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print(f"Failed: {len(errors)} error(s), {count} template(s) found.")
        return 1
    print(f"OK: {count} template(s) checked; index is consistent.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
