"""Close-type actions carry window-list evidence, and ok receipts say what they prove."""

import pytest

from freefall.live.seed_agent import (
    _ActionFeedback,
    _WINDOW_CHANGED,
    _WINDOW_UNCHANGED,
    _annotate_effect,
    _window_verdict,
)
from freefall.live.seed_trace import reply_hint


@pytest.mark.parametrize(
    "status, verdict",
    [
        ("press cmd q (ok, window closed)", "closed"),
        ("click 1 2 (ok, window changed)", "changed"),
        ("click 1 2 (ok, window unchanged)", "unchanged"),
        ("click 1 2 (ok)", None),
    ],
)
def test_window_verdict_reads_only_the_receipt_suffix(status, verdict):
    assert _window_verdict(["click 1 2 (ok)", status]) == verdict


@pytest.mark.parametrize(
    "status, effect",
    [
        ("press cmd q (ok, window closed)", "observed"),
        ("click 1 2 (ok, window changed)", "unknown"),
        ("click 1 2 (ok, window unchanged)", "unknown"),
    ],
)
def test_ok_receipt_carries_window_evidence(status, effect):
    result = _annotate_effect({"ok": True, "done": [status]})
    assert result["effect"] == effect
    assert result["hint"]
    if status.endswith("(ok, window unchanged)"):
        assert result["window_unchanged"] is True
    if status.endswith("(ok, window changed)"):
        assert result["window_changed"] is True


def test_plain_ok_receipt_is_left_untouched():
    # No client verdict, no annotation: ordinary actions keep upstream shape.
    result = {"ok": True, "done": ["click 1 2 (ok)"]}
    assert _annotate_effect(result) == {"ok": True, "done": ["click 1 2 (ok)"]}
    assert "effect" not in result and "hint" not in result


def test_existing_effect_or_hint_is_never_overwritten():
    kept = {"ok": True, "effect": "observed", "done": ["click 1 2 (ok)"]}
    assert _annotate_effect(kept) is kept and kept["effect"] == "observed"
    hinted = {"ok": True, "hint": "只根据像素变化核对", "done": ["click 1 2 (ok)"]}
    assert _annotate_effect(hinted)["hint"] == "只根据像素变化核对"
    failed = {"ok": False, "error": "no_target_app", "done": []}
    assert _annotate_effect(failed) == failed


def test_unchanged_window_blocks_retry_and_explains():
    result = _annotate_effect({"ok": True, "done": ["click 1 2 (ok, window unchanged)"]})
    fb = _ActionFeedback()
    assert fb.unconfirmed(result) == _WINDOW_UNCHANGED
    assert "没有检测到窗口关闭" in _WINDOW_UNCHANGED
    assert fb.wait_for_user is True
    # Only the first notice is spoken.
    assert fb.unconfirmed(result) == ""


def test_changed_window_blocks_retry_and_explains():
    result = _annotate_effect({"ok": True, "done": ["press cmd w (ok, window changed)"]})
    fb = _ActionFeedback()
    assert fb.unconfirmed(result) == _WINDOW_CHANGED
    assert "标题或布局有变化" in _WINDOW_CHANGED
    assert fb.wait_for_user is True


def test_claim_hint_covers_close_claims_only():
    assert reply_hint("已经帮你关掉了。")
    assert reply_hint("窗口已关闭，标签页也关了。")
    assert reply_hint("I have closed the window.")
    assert not reply_hint("好的，正在关闭。")
