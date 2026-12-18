"""Tạo fingerprint SHA-256 theo danh sách tệp được giao (G1 D-01/D-02)."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ASSIGNMENT = REPO_ROOT / "audit" / "assigned_files.csv"
DEFAULT_OUTPUT = REPO_ROOT / "audit" / "file_fingerprints.csv"
DEFAULT_MANIFEST = REPO_ROOT / "audit" / "manifest.csv"
REQUIRED_ASSIGNMENT_COLUMNS = {
    "file_name",
    "relative_path",
    "record_scope",
    "scope_version",
    "assignment_reported_by",
    "confirmation_date",
    "confirmation_source",
    "notes",
}
OUTPUT_COLUMNS = (
    "file_name",
    "relative_path",
    "file_version",
    "file_size_bytes",
    "sha256",
    "scope_version",
    "scan_utc",
)
MANIFEST_COLUMNS = (
    "file_name",
    "relative_path",
    "file_version",
    "file_size_bytes",
    "sha256",
    "scope_version",
    "scan_utc",
)
CHUNK_BYTES = 8 * 1024 * 1024


def fingerprint(path: Path) -> tuple[int, str]:
    """Tính SHA-256 theo luồng, không nạp toàn tệp vào RAM."""
    before = path.stat()
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(CHUNK_BYTES), b""):
            digest.update(chunk)
    after = path.stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise RuntimeError(f"Tệp thay đổi trong lúc đọc: {path.name}")
    return after.st_size, digest.hexdigest()


def write_csv_atomic(
    output: Path,
    rows: list[dict[str, str | int]],
    columns: tuple[str, ...],
) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        destination.flush()
        os.fsync(destination.fileno())
    temporary.replace(output)


def build_fingerprints(
    assignment: Path,
    output: Path,
    manifest_output: Path,
    data_root: Path | None = None,
) -> list[dict[str, str | int]]:
    if output.resolve() == manifest_output.resolve():
        raise ValueError("File fingerprints và manifest phải là hai tệp riêng.")

    with assignment.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        columns = set(reader.fieldnames or [])
        missing = REQUIRED_ASSIGNMENT_COLUMNS - columns
        if missing:
            raise ValueError(f"Thiếu cột trong danh sách phân công: {sorted(missing)}")
        assignments = list(reader)

    if not assignments:
        raise ValueError("Danh sách tệp được giao đang rỗng.")
    names = [row["file_name"] for row in assignments]
    if len(names) != len(set(names)):
        raise ValueError("Danh sách phân công có file_name trùng.")

    scan_utc = datetime.now(timezone.utc).isoformat(timespec="seconds")
    fingerprints: list[dict[str, str | int]] = []
    for index, row in enumerate(assignments, start=1):
        if row["record_scope"] != "all_csv_records":
            raise ValueError(f"record_scope chưa được hỗ trợ: {row['record_scope']}")
        if not row["relative_path"] or Path(row["relative_path"]).is_absolute():
            raise ValueError(f"relative_path không hợp lệ: {row['relative_path']}")
        path = (
            (data_root / row["file_name"]).resolve()
            if data_root is not None
            else (REPO_ROOT / row["relative_path"]).resolve()
        )
        if not path.is_file() or path.name != row["file_name"]:
            raise FileNotFoundError(f"Không khớp tên/đường dẫn trong danh sách: {row['file_name']}")

        size_bytes, sha256 = fingerprint(path)
        item = {
            "file_name": path.name,
            "relative_path": row["relative_path"],
            "file_version": "v1",
            "file_size_bytes": size_bytes,
            "sha256": sha256,
            "scope_version": row["scope_version"],
            "scan_utc": scan_utc,
        }
        fingerprints.append(item)
        print(json.dumps({"file": path.name, "index": index, "of": len(assignments), "bytes": size_bytes, "sha256": sha256}, ensure_ascii=False))

    write_csv_atomic(output, fingerprints, OUTPUT_COLUMNS)
    write_csv_atomic(manifest_output, fingerprints, MANIFEST_COLUMNS)
    return fingerprints


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assignment", type=Path, default=DEFAULT_ASSIGNMENT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--manifest-output", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument(
        "--data-root",
        type=Path,
        default=None,
        help="Thư mục chứa các file được giao; nếu bỏ trống dùng relative_path trong assigned_files.csv.",
    )
    args = parser.parse_args()

    rows = build_fingerprints(args.assignment, args.output, args.manifest_output, args.data_root)
    print(json.dumps({"files_fingerprinted": len(rows), "total_file_size_bytes": sum(int(row["file_size_bytes"]) for row in rows), "output": str(args.output), "manifest": str(args.manifest_output)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
