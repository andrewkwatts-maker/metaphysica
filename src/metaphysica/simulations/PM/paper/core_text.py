"""Abstract and introduction text for the core paper (D-025), from live state.

Every number is a placeholder filled from the engine: the geometry fragments
(``geometry_narration.fragments``), the closed-geometry certificate, the
scoreboard and chi-squared (``conclusions.load_fit_summary``) and the path
summaries. A source that is missing prints OPEN, never a number. The
templates contain no digits except inside placeholders; a test enforces it.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional, Tuple

from metaphysica.simulations.PM.paper.core_manifest import CORE_MANIFEST

_OPEN = "OPEN"
_SEED_24_PATH = "b3_seed--seed_24"
_MAIN_PATH = "main"


def _cert() -> Dict[str, Dict[str, Any]]:
    from metaphysica.simulations.PM.geometry.closed_geometry.certificate import (
        certificate,
    )
    return {t["label"]: t for t in certificate()}


def _fit_text() -> str:
    """Scoreboard and chi-squared, or OPEN with the reason."""
    from metaphysica.simulations.PM.paper.conclusions import load_fit_summary

    fit = load_fit_summary()
    if not fit["available"]:
        return "%s (%s)" % (_OPEN, fit["why"])
    c = fit["counts"]
    return ("%d pass, %d marginal, %d tension and %d fail, with chi-squared "
            "%.3g over %d scored rows" % (c["pass"], c["marginal"],
                                         c["tension"], c["fail"],
                                         fit["chi2"], fit["n"]))


def _path_summary(name: str) -> Optional[Dict[str, Any]]:
    """Scoreboard and chi2 for ``name`` from the committed path snapshot.

    Not ``autogen_dir()/paths``: a path run has none, so the prose would
    differ from main in every run (see ``path_snapshot``).
    """
    from metaphysica.simulations.PM.paper.path_snapshot import load

    return load(name)


def _path_phrase(name: str) -> str:
    s = _path_summary(name)
    if s is None:
        return _OPEN
    return "%d pass and %d fail, chi-squared %.5g over %d dof" % (
        s["scoreboard"]["PASS"], s["scoreboard"]["FAIL"],
        s["chi2"]["value"], s["chi2"]["dof"])


def _compare() -> str:
    """Whether the retired seed scores better, from the two summaries."""
    main, old = _path_summary(_MAIN_PATH), _path_summary(_SEED_24_PATH)
    if main is None or old is None:
        return _OPEN
    better = (old["scoreboard"]["PASS"] > main["scoreboard"]["PASS"]
              and old["chi2"]["value"] < main["chi2"]["value"])
    return ("it fits the data better" if better
            else "it does not fit the data better")


def _values(cert: Optional[Dict[str, Dict[str, Any]]] = None
            ) -> Dict[str, str]:
    """Placeholder values shared by the abstract and the introduction."""
    from metaphysica.simulations.PM.geometry.geometry_narration import (
        fragments,
    )

    cert = cert or _cert()
    t13, t10, t11 = cert["(CG.13)"], cert["(CG.10)"], cert["(CG.11)"]
    ev = t13["evidence"]
    vals = dict(fragments("html"))
    vals.update(
        joyce=ev["conclusions"][0]["by"].split(";")[0],
        n_held=str(ev["n_held"]), n_hyp=str(ev["n_hypotheses"]),
        verdict=ev["verdict"].replace("_", " ").lower(),
        cg5=cert["(CG.5)"]["label"], cg9=cert["(CG.9)"]["label"],
        cg10=t10["label"], cg11=t11["label"],
        cg_held=str(sum(1 for t in cert.values() if t["holds"])),
        cg_total=str(len(cert)), fit=_fit_text(),
        main_path=_path_phrase(_MAIN_PATH),
        seed24_path=_path_phrase(_SEED_24_PATH), compare=_compare(),
    )
    return vals


_HEAD = (
    "<p>Principia Metaphysica is a speculative geometric model and has not "
    "been peer reviewed.</p>"
    "<p><strong>Assumed.</strong> The model starts from {bulk}, split into "
    "two shadows. This is a postulate; nothing below derives it.</p>"
    "<p><strong>Geometry.</strong> The internal space of each shadow is "
    "{manifold}, {construction}: a closed manifold with {betti_pair} and "
    "{n_gen_route}. "
)
_EXISTS = (
    "A metric of holonomy exactly G<sub>2</sub> exists by {joyce}: {n_held} "
    "of {n_hyp} hypotheses are measured on the active seed and hold "
    "({verdict})."
)
_NOT_ESTABLISHED = (
    "A metric of holonomy exactly G<sub>2</sub> is not established on this "
    "path: {n_held} of {n_hyp} hypotheses of {joyce} hold."
)
_NO_METRIC = (
    " No explicit metric is claimed; none is known for any compact "
    "G<sub>2</sub> manifold.</p>"
)
_GAUGE = "the gauge content {cg5}"
_K3 = "one K3 surface per singular involution {cg9}"
_NO_GAUGE_K3 = (
    "The gauge content and the K3 surfaces are not established on this path. "
)
_NEGATIVE_G2 = (
    "holonomy exactly G<sub>2</sub> excludes the confining sector that "
    "racetrack stabilisation needs {cg10}"
)
_NEGATIVE_FLUX = (
    "the leading flux potential cannot accelerate the universe {cg11}"
)
_TAIL = (
    "<p><strong>Against data.</strong> Scoreboard: {fit}. The model does not "
    "fit the data globally. Chirality, moduli stabilisation, dark energy and "
    "flavour are open.</p>"
)

_INTRO_PARAS = {
    "problem": (
        "<h3>The problem</h3><p>The Standard Model leaves its own parameters "
        "free: gauge couplings, the number of generations, fermion masses "
        "and mixing, the Higgs scale and the dark-energy equation of state "
        "are inputs. Kaluza-Klein and M-theory programmes ask whether they "
        "can instead be read from the geometry of extra dimensions. This "
        "paper tests that question on one concrete geometry and reports "
        "where it succeeds and where it does not.</p>"),
    "idea": (
        "<h3>The one idea</h3><p>Physics is read from the topology of one "
        "compact {space}, {manifold}, {construction}, with "
        "{betti_pair}. The integers counted on it are the inputs to the "
        "chain below. {postulates} The manifold is {structure}; "
        "{existence}, and no explicit metric is claimed.</p>"),
    "chain_head": "<h3>The chain of the argument</h3>",
    "status": (
        "<h3>What is proved, calibrated and failing</h3>"
        "<p><strong>Proved.</strong> {cg_held} of {cg_total} statements of "
        "the closed-geometry certificate hold on the active seed. "
        "{metric}</p>"
        "<p><strong>Calibrated.</strong> A quantity that needs a number the "
        "topology does not fix, such as the K&auml;hler modulus Re(T), is a "
        "calibration. It is labelled CALIBRATED wherever it appears, and a "
        "result computed with it is not a prediction.</p>"
        "<p><strong>Failing.</strong> Scoreboard: {fit}. Chirality, moduli "
        "stabilisation, dark energy and flavour are open. "
        "{this_path}In the last published path comparison the default path "
        "scores {main_path}; the retired seed scores {seed24_path} "
        "({compare}). The default path is kept because it has a closure "
        "theorem ({joyce}), which the retired seed lacks "
        "(<a href=\"paths.html#b3_seed--seed_24\">path comparison</a>).</p>"),
    "reading": (
        "<h3>How to read this paper</h3><p>The core argument is the "
        "sections listed above, in that order; the paper page opens on it. "
        "Choose &ldquo;Full paper&rdquo; to see every section, where the "
        "rest are marked supplementary. The previous introduction is kept "
        "unchanged as the extended introduction (supplementary). Section 7 "
        "reports the conclusions, including every failure.</p>"),
}


_BULK_ONLY = ("The only postulate is the bulk: {bulk}, split into two "
              "shadows.")
_BULK_AND_SPACE = ("Two things are postulated: the manifold itself, and the "
                   "bulk: {bulk}, split into two shadows.")
_IS_THEOREM = "its existence is a theorem (Section 2.4), not an assumption"
_NOT_THEOREM = ("a metric of holonomy exactly G<sub>2</sub> on it is not "
                "established on this path (Section 2.4)")
_METRIC_RESTS = ("Existence of the holonomy-G<sub>2</sub> metric rests on "
                 "{joyce}, with {n_held} of {n_hyp} hypotheses measured.")
_METRIC_OPEN = ("Existence of a holonomy-G<sub>2</sub> metric is not "
                "established on this path: {n_held} of {n_hyp} hypotheses of "
                "{joyce} hold.")


def _departures() -> Dict[str, str]:
    """Fork -> option for every departure from the default path."""
    from metaphysica.simulations.core import variants

    with variants.untracked():
        live = {fork: variants.resolve(fork) for fork in variants.FORKS}
    return variants.selection.canonical_departures(live)


def _this_path() -> str:
    """Names the departures on an alternative path; empty on the default."""
    rows = sorted(_departures().items())
    if not rows:
        return ""
    return ("This build runs an alternative path (%s). "
            % ", ".join("%s = %s" % r for r in rows))


def _fill(template: str, vals: Dict[str, str]) -> str:
    return template.format(**vals)


def _existence_claimed(cert: Dict[str, Dict[str, Any]]) -> bool:
    """CG.13 holds and the real form in force has a G2 holonomy to speak of."""
    from metaphysica.simulations.PM.geometry.geometry_narration import (
        holonomy_claim,
    )

    return bool(cert["(CG.13)"]["holds"]
                and holonomy_claim()["may_claim_g2_holonomy"])


def _follows(cert: Dict[str, Dict[str, Any]]) -> str:
    """The "What follows" paragraph, naming only statements that hold."""
    named = [text for label, text in (("(CG.5)", _GAUGE), ("(CG.9)", _K3))
             if cert[label]["holds"]]
    lead = "" if named else _NO_GAUGE_K3
    items = named + ["{chi_eff}"]
    listed = " and ".join(filter(None, [", ".join(items[:-1]), items[-1]]))
    negative = [text for label, text in (("(CG.10)", _NEGATIVE_G2),
                                         ("(CG.11)", _NEGATIVE_FLUX))
                if cert[label]["holds"]]
    count = {0: "", 1: " One result is negative: %s.",
             2: " Two results are negative: %s, and %s."}[len(negative)]
    return ("<p><strong>What follows.</strong> " + lead
            + "Read from the topology: " + listed + "."
            + count % tuple(negative) + "</p>")


def abstract_parts() -> Tuple[str, Dict[str, str]]:
    """The abstract template and its live placeholder values."""
    cert = _cert()
    existence = _EXISTS if _existence_claimed(cert) else _NOT_ESTABLISHED
    template = _HEAD + existence + _NO_METRIC + _follows(cert) + _TAIL
    return template, _values(cert)


def abstract_html() -> str:
    """The abstract, rendered from live state."""
    template, vals = abstract_parts()
    return _fill(template, vals)


def abstract_summary() -> str:
    """One-sentence abstract for the section header."""
    cert = _cert()
    existence = ("existing by {joyce}" if _existence_claimed(cert) else
                 "with existence of a holonomy-G<sub>2</sub> metric not "
                 "established on this path")
    return _fill(
        "A speculative geometric model: {bulk}, split into two shadows, each "
        "with internal space {manifold}, {betti_pair}, " + existence + ". "
        "The model does not fit the data globally.", _values(cert))


def chain_items() -> List[str]:
    """One sentence per core step, from the manifest."""
    return ["<strong>Section %s.</strong> %s" % (sid, role)
            for sid, role in CORE_MANIFEST if sid not in ("0", "1")]


def intro_parts() -> Tuple[Dict[str, str], Dict[str, str]]:
    """Introduction paragraph templates and their live values."""
    from metaphysica.simulations.PM.paper.introduction_text import (
        is_reachable,
    )

    cert = _cert()
    vals = _values(cert)
    claimed = _existence_claimed(cert)
    vals.update(
        space="G<sub>2</sub> manifold" if claimed else "7-manifold",
        postulates=_fill(_BULK_ONLY if is_reachable() else _BULK_AND_SPACE,
                         vals),
        existence=_IS_THEOREM if claimed else _NOT_THEOREM,
        metric=_fill(_METRIC_RESTS if claimed else _METRIC_OPEN, vals),
        this_path=_this_path())
    return _INTRO_PARAS, vals


def intro_blocks_html() -> List[Tuple[str, Any]]:
    """Ordered ('html', text) or ('list', items) pairs for the introduction."""
    paras, vals = intro_parts()
    out: List[Tuple[str, Any]] = [
        ("html", _fill(paras["problem"], vals)),
        ("html", _fill(paras["idea"], vals)),
        ("html", paras["chain_head"]),
        ("list", chain_items()),
        ("html", _fill(paras["status"], vals)),
        ("html", _fill(paras["reading"], vals)),
    ]
    return out
