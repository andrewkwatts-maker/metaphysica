"""``metaphysica.path_patch/2``: every file of main's build lands in one bucket.

``files`` (patched), ``same`` (the published copy is main's), ``own`` (the
path's file, copied) or ``withheld`` (with the reason). A name that is not
listed is withheld by the loader, so main's copy is never borrowed.
"""
from __future__ import annotations

import copy
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence

from .diff import apply_patch, diff
from .patch import file_ops, roundtrip_ok
from .records_io import PathFailed, load_json, sha256_file
from .volatile import mask, matches

SCHEMA = "metaphysica.path_patch/2"
OWN_FILES = ("build_status.json", "fork_reads.json")   # copied whole
DIFFERS = "published copy differs from this build"
PLOT_KEYS = (("file", "path"), ("preview_file", "preview_path"))


@dataclass
class PathPatch:
    """A path's patch document, the changed-but-unpublished names, and copies."""
    doc: dict
    unverified: List[str] = field(default_factory=list)
    copies: Dict[str, Path] = field(default_factory=dict)


def empty_doc(path_id: str, main_build: str) -> dict:
    return {"schema": SCHEMA, "path": path_id, "main_build": main_build,
            "files": {}, "same": {}, "own": {}, "withheld": {}, "assets": {}}


def failed_outputs(failed_ids: Sequence[str],
                   step_outputs: Mapping[str, Sequence[str]]) -> Dict[str, str]:
    """``{file name: failed step id}`` for the outputs of the failed steps."""
    out: Dict[str, str] = {}
    for sid in failed_ids:
        for name in step_outputs.get(sid, ()):
            out.setdefault(name, sid)
    return out


class Classifier:
    """Sorts each file name of one path build into its bucket."""

    def __init__(self, base: Any, path_id: str, path_auto: Path, main_build: str,
                 failed: Mapping[str, str],
                 plots_manifest: Optional[str] = None) -> None:
        self.base, self.pid, self.auto = base, path_id, Path(path_auto)
        self.failed, self.plots = dict(failed), plots_manifest
        self.out = PathPatch(empty_doc(path_id, main_build))

    def run(self) -> PathPatch:
        own = {n for n in OWN_FILES if (self.auto / n).is_file()}
        for name in sorted(set(self.base.raw) | self.base.broken | own):
            if name in OWN_FILES:
                self._own(name)
            elif name in self.failed:
                self._failed_step(name)
            elif name in self.base.broken:
                self._withhold(name, "unverified")
            elif not (self.auto / name).is_file():
                self._withhold(name, "missing on path")
            else:
                self._compare(name)
        return self.out

    def _withhold(self, name: str, reason: str) -> None:
        self.out.doc["withheld"][name] = reason

    def _own(self, name: str) -> None:
        if not (self.auto / name).is_file():
            self._withhold(name, "missing on path")
            return
        self.out.copies[name] = self.auto / name
        self.out.doc["own"][name] = "paths/%s/files/%s" % (self.pid, name)

    def _failed_step(self, name: str) -> None:
        self._withhold(name, "failed step %s" % self.failed[name])
        target = self.auto / name
        if name not in self.base.raw or not target.is_file():
            return
        try:
            got = load_json(target)
        except (ValueError, OSError):
            got = None
        if file_ops(self.base.raw[name], got, self.base.patterns[name],
                    self.base.masked[name]):
            self.out.unverified.append(name)    # a difference not published

    def _compare(self, name: str) -> None:
        try:
            got = load_json(self.auto / name)
        except (ValueError, OSError) as exc:
            raise PathFailed("%s unreadable (%s)" % (name, exc))
        raw, pats = self.base.raw[name], self.base.patterns[name]
        if name == self.plots:
            got = self._path_plots(raw)
            # A twin without plots must not mask the whole list away.
            pats = [p for p in pats if p not in ("", "/plots")]
        ops = file_ops(raw, got, pats)
        if ops and not roundtrip_ok(raw, got, ops, pats):
            raise PathFailed("round-trip failed for %s" % name)
        if ops:
            self._patched(name, got, ops, pats)
        else:
            self._same(name, pats)

    def _published(self, name: str):
        """``(sha, document)`` of the published file, or None."""
        pub = self.base.pub / name
        try:
            return sha256_file(pub), load_json(pub)
        except (ValueError, OSError):
            return None

    def _is_main(self, name: str, sha: str, pub: Any,
                 pats: List[str]) -> bool:
        """Is the whole published copy main's, volatile places aside?"""
        return sha == sha256_file(self.base.main / name) or \
            diff(mask(pub, pats), mask(self.base.raw[name], pats)) == []

    def _same(self, name: str, pats: List[str]) -> None:
        """The path equals main here: is the published copy main's too?"""
        found = self._published(name)
        if found is None:
            self._withhold(name, "unverified")
        elif self._is_main(name, *found, pats):
            self.out.doc["same"][name] = found[0]
        else:
            self._withhold(name, DIFFERS)

    def _patched(self, name: str, got: Any, ops: list, pats: List[str]) -> None:
        found = self._published(name)
        entry, reason = None, "unverified"
        if found is not None and not self._is_main(name, *found, pats):
            reason = DIFFERS
        elif found is not None:
            entry = self._entry(*found, got, ops, pats)
        if entry is not None:
            self.out.doc["files"][name] = entry
            return
        self._withhold(name, reason)
        if name != self.plots:            # synthesized: not a path result
            self.out.unverified.append(name)

    def _entry(self, sha: str, pub: Any, got: Any, ops: list,
               pats: List[str]) -> Optional[dict]:
        """The ``files`` entry, or None when the ops do not apply."""
        try:
            applied = apply_patch(pub, ops)
        except (KeyError, ValueError, TypeError):
            return None
        volatile = [op for op in diff(applied, got) if matches(op["path"], pats)]
        return {"base_sha256": sha, "ops": ops, "volatile_ops": volatile}

    def _path_plots(self, main_manifest: Any) -> Any:
        """Main's plot list as this path has it: its own images, or none."""
        doc = copy.deepcopy(main_manifest)
        entries = doc.get("plots") if isinstance(doc, dict) else None
        if not isinstance(entries, list):
            raise PathFailed("%s has no plots list" % self.plots)
        for entry in entries:
            for file_key, path_key in PLOT_KEYS:
                if entry.get(file_key):
                    self._plot_asset(entry, file_key, path_key)
        return doc

    def _plot_asset(self, entry: dict, file_key: str, path_key: str) -> None:
        name = str(entry[file_key])
        if "/" in name or "\\" in name or ".." in name:
            raise PathFailed("bad plot file name %r" % name)
        rel = "plots/" + name
        if (self.auto / rel).is_file():
            url = "paths/%s/files/%s" % (self.pid, rel)
            self.out.copies[rel] = self.auto / rel
            self.out.doc["assets"][rel] = url
            entry[path_key] = "AutoGenerated/" + url
            return
        self.out.doc["assets"][rel] = None
        if file_key == "file":
            entry["not_built_on_path"] = True


def write_copies(patch: PathPatch, path_dir: Path) -> None:
    """Replace ``<path_dir>/files`` with this patch's own files and images."""
    target = Path(path_dir) / "files"
    if target.is_dir():
        shutil.rmtree(target)
    for rel, src in patch.copies.items():
        dest = target / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
