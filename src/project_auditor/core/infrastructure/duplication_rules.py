from __future__ import annotations

import hashlib
from collections import defaultdict
from pathlib import Path

from project_auditor.core.domain.models import Issue, Severity
from project_auditor.core.domain.ports import AnalysisRule
from project_auditor.core.infrastructure.rules import _read_text

# ponytail: byte-identical files only — catches copy-pasted assets/components
# verbatim, not near-duplicates (renamed vars, resized images). Good enough
# signal for "did someone copy-paste this file"; a perceptual/AST diff would
# catch near-duplicates too, add if this misses too much.
_DUPLICATE_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico", ".bmp",
    ".tsx", ".jsx", ".vue", ".py", ".ts", ".js",
}
_MAX_HASH_SIZE = 10_000_000

_ASSET_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico", ".bmp", ".woff", ".woff2", ".ttf", ".otf"}


class DuplicateFileRule(AnalysisRule):
    """Flags files that are byte-for-byte identical (duplicate images, components, services)."""

    name = "duplicate-file"

    def analyze(self, root: Path, files: list[Path]) -> list[Issue]:
        by_hash: dict[str, list[Path]] = defaultdict(list)
        for file in files:
            if file.suffix.lower() not in _DUPLICATE_EXTENSIONS:
                continue
            try:
                if not (0 < file.stat().st_size <= _MAX_HASH_SIZE):
                    continue
                digest = hashlib.sha256(file.read_bytes()).hexdigest()
            except OSError:
                continue
            by_hash[digest].append(file)

        issues: list[Issue] = []
        for paths in by_hash.values():
            if len(paths) < 2:
                continue
            original, *duplicates = sorted(paths)
            for duplicate in duplicates:
                issues.append(
                    Issue(
                        rule=self.name,
                        severity=Severity.MEDIUM,
                        message=f"Duplicate of {original.relative_to(root)}",
                        file=duplicate.relative_to(root),
                    )
                )
        return issues


class OrphanAssetRule(AnalysisRule):
    """Flags asset files (images/fonts) whose filename never appears in any other project file."""

    name = "orphan-asset"

    def analyze(self, root: Path, files: list[Path]) -> list[Issue]:
        assets = [f for f in files if f.suffix.lower() in _ASSET_EXTENSIONS]
        if not assets:
            return []

        unreferenced = {a.name for a in assets}
        for file in files:
            if not unreferenced or file.suffix.lower() in _ASSET_EXTENSIONS:
                continue
            text = _read_text(file)
            if text is None:
                continue
            unreferenced -= {name for name in unreferenced if name in text}

        return [
            Issue(
                rule=self.name,
                severity=Severity.LOW,
                message=f"Asset '{asset.name}' is not referenced anywhere in the project",
                file=asset.relative_to(root),
            )
            for asset in assets
            if asset.name in unreferenced
        ]


DEFAULT_DUPLICATION_RULES: tuple[AnalysisRule, ...] = (
    DuplicateFileRule(),
    OrphanAssetRule(),
)
