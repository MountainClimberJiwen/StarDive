"""The live instruction block must describe only the two real execution modes."""

from freefall.live.seed_agent import _INSTRUCTIONS


def test_close_guidance_prefers_key_chords_over_corner_clicks():
    assert 'cua.press("cmd+w")' in _INSTRUCTIONS
    assert 'cua.press("cmd+q")' in _INSTRUCTIONS
    # The red-corner click is the unreliable path this guidance replaces.
    assert "小红点" in _INSTRUCTIONS


def test_window_verdict_words_are_explained():
    for word in ("window closed", "window changed", "window unchanged"):
        assert word in _INSTRUCTIONS
    assert "没有 window 信息时只说已经发出、效果待核对" in _INSTRUCTIONS


def test_removed_modes_are_not_mentioned():
    # guide and dry-run were removed (ADR 0003): the prompt must not promise them.
    assert "指导模式" not in _INSTRUCTIONS
    assert "预演模式" not in _INSTRUCTIONS
