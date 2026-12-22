"""The introduction's map paragraph and abstract stay under the sentence limit.

The published build reported both as long sentences (65 and 86 words).
"""
import pytest

from metaphysica.generators import prose_lint as pl
from metaphysica.simulations.PM.paper.introduction import IntroductionExtendedV16


@pytest.fixture(scope="module")
def section():
    return IntroductionExtendedV16().get_section_content()


def test_abstract_has_no_long_sentence(section):
    assert pl.long_sentences("abstract", section.abstract) == []


def test_top_down_map_has_no_long_sentence(section):
    block, = [b for b in section.content_blocks if b.label == "top-down-map"]
    assert pl.long_sentences("top-down-map", block.content) == []
