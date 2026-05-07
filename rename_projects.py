#!/usr/bin/env python3

import json
import sys
from pathlib import Path


def load_json_array(path: Path) -> list[str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"Missing file: {path}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON in {path}: {exc}")

    if not isinstance(data, list) or not all(isinstance(item, str) for item in data):
        raise SystemExit(f"{path} must contain a JSON array of strings")

    return data


def main() -> int:
    base_dir = Path(__file__).resolve().parent
    current_names = load_json_array(base_dir / "projects.json")
    replacement_file = Path(sys.argv[1]) if len(sys.argv) > 1 else base_dir / "replace.json"
    replacement_names = load_json_array(replacement_file)

    if len(current_names) != len(replacement_names):
        raise SystemExit(
            f"Count mismatch: projects.json has {len(current_names)} names, "
            f"but {replacement_file.name} has {len(replacement_names)} names"
        )

    if len(set(replacement_names)) != len(replacement_names):
        raise SystemExit(f"{replacement_file.name} contains duplicate target names")

    current_paths = [base_dir / name for name in current_names]
    missing = [str(path.name) for path in current_paths if not path.exists()]
    if missing:
        raise SystemExit(f"These project folders do not exist: {', '.join(missing)}")

    final_paths = [base_dir / name for name in replacement_names]
    occupied = [
        path.name
        for old_name, path in zip(current_names, final_paths)
        if path.exists() and path.name != old_name
    ]
    if occupied:
        raise SystemExit(
            "These target names already exist and would be overwritten: "
            + ", ".join(occupied)
        )

    temp_paths: list[tuple[Path, Path]] = []
    for index, old_path in enumerate(current_paths):
        temp_path = base_dir / f".rename_tmp_{index:04d}"
        if temp_path.exists():
            raise SystemExit(f"Temporary path already exists: {temp_path.name}")
        old_path.rename(temp_path)
        temp_paths.append((temp_path, final_paths[index]))

    for temp_path, final_path in temp_paths:
        temp_path.rename(final_path)

    (base_dir / "projects.json").write_text(
        json.dumps(replacement_names, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Renamed {len(replacement_names)} project folders successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
