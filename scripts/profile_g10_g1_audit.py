"""Đo riêng thời gian audit CSV đầy đủ và parser title G1 trong Docker."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import resource
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import audit_giant
import audit_titles


REPO_ROOT = Path(__file__).resolve().parents[1]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def peak_rss_bytes() -> int:
    # Linux reports ru_maxrss in KiB.
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024)


def profile(data_root: Path, artifact_dir: Path, summary_path: Path) -> dict[str, Any]:
    data_root = data_root.resolve()
    artifact_dir = artifact_dir.resolve()
    summary_path = summary_path.resolve()
    if artifact_dir.exists() and any(artifact_dir.iterdir()):
        raise FileExistsError(f"Thư mục profile đã có dữ liệu: {artifact_dir}")
    artifact_dir.mkdir(parents=True, exist_ok=True)
    assignment = REPO_ROOT / "audit" / "assigned_files.csv"
    fingerprints = REPO_ROOT / "audit" / "file_fingerprints.csv"
    csv_audit_dir = artifact_dir / "csv_audit"
    title_audit_dir = artifact_dir / "title_audit"

    csv_started = time.perf_counter()
    csv_result = audit_giant.run_audit(
        assignment, data_root, csv_audit_dir, trace_size=30, fingerprints_path=fingerprints
    )
    csv_seconds = time.perf_counter() - csv_started

    title_started = time.perf_counter()
    title_audit_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(csv_audit_dir / "sample_trace.csv", title_audit_dir / "sample_trace.csv")
    title_result = audit_titles.audit_titles(
        assignment, csv_audit_dir / "audit_log.jsonl", data_root, title_audit_dir
    )
    title_seconds = time.perf_counter() - title_started

    output_paths = sorted(path for path in artifact_dir.rglob("*") if path.is_file())
    result = {
        "profile_id": "G10_G1_AUDIT_TITLE_current_14_v1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "isolated profile rerun; official G1 audit and locked corpus outputs are not overwritten",
        "data_root": str(data_root),
        "file_count": csv_result["files_read"],
        "row_count": csv_result["total_rows"],
        "csv_audit_wall_seconds_including_fingerprint_hash_and_csv_scan": csv_seconds,
        "title_parser_wall_seconds_including_style0_read_and_output": title_seconds,
        "audit_plus_title_parser_wall_seconds": csv_seconds + title_seconds,
        "process_peak_rss_bytes_across_both_stages": peak_rss_bytes(),
        "python_version": platform.python_version(),
        "machine": platform.machine(),
        "validation": {
            "csv_audit_passed": csv_result["passed"],
            "files_read": csv_result["files_read"],
            "total_rows": csv_result["total_rows"],
            "unique_valid_doi_count": csv_result["unique_valid_doi_count"],
            "title_files_read": title_result["files_read"],
            "style0_rows": title_result["style0_record_count"],
            "unique_title_doi_count": title_result["style0_unique_doi_count"],
            "title_candidate_count": title_result["title_candidate_count"],
            "parser_status_counts": title_result["parser_status_counts"],
            "record_counts_reconcile": title_result["record_counts_reconcile"],
            "file_style0_counts_match_full_csv_audit": title_result["file_style0_counts_match_full_csv_audit"],
            "title_accuracy": "not_evaluated_without_human_gold",
        },
        "input_sha256": {
            str(assignment.relative_to(REPO_ROOT)): sha256_file(assignment),
            str(fingerprints.relative_to(REPO_ROOT)): sha256_file(fingerprints),
            "scripts/audit_giant.py": sha256_file(Path(audit_giant.__file__)),
            "scripts/audit_titles.py": sha256_file(Path(audit_titles.__file__)),
            "scripts/fingerprint_assigned_files.py": sha256_file(Path(audit_giant.fingerprint_assigned_files.__file__)),
        },
        "outputs": {
            str(path.relative_to(artifact_dir)): {"bytes": path.stat().st_size, "sha256": sha256_file(path)}
            for path in output_paths
        },
    }
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=Path("/data/giant"))
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    args = parser.parse_args()
    result = profile(args.data_root, args.artifact_dir, args.summary)
    print(json.dumps({key: result[key] for key in (
        "profile_id", "file_count", "row_count",
        "csv_audit_wall_seconds_including_fingerprint_hash_and_csv_scan",
        "title_parser_wall_seconds_including_style0_read_and_output",
        "audit_plus_title_parser_wall_seconds", "process_peak_rss_bytes_across_both_stages", "validation"
    )}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
