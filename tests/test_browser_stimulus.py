"""Headless-browser checks for the PsychoSync stimulus blueprint.

Install:
    pip install -r requirements.txt
    pip install playwright
    playwright install chromium

Run:
    pytest -q tests/test_browser_stimulus.py

The local adapter below validates rendered structure from the project's
jsPsych-oriented blueprint. It does not bundle the jsPsych runtime and cannot
establish a universal perceptual safety threshold.
"""
from __future__ import annotations

import json
from collections.abc import Iterator
from typing import Any

import pytest
from playwright.sync_api import Browser, Page, sync_playwright

from PsychoSync.cognitive_decoder import CognitiveStateSignature
from PsychoSync.stimulus_generator import (
    MAX_STIMULUS_DENSITY,
    MAX_TRIAL_DURATION_MS,
    MIN_STIMULUS_DENSITY,
    MIN_TRIAL_DURATION_MS,
    mutate_stimulus_matrix,
)


def _matrix() -> dict[str, Any]:
    """Compile a deterministic stimulus matrix through the production module."""
    signature = CognitiveStateSignature(
        attentional_drift_index=0.25,
        semantic_entropy=0.4,
        estimated_cognitive_load=0.35,
        decision_bias_risk=0.2,
        attentional_bottleneck_risk=False,
    )
    return mutate_stimulus_matrix(signature)


def _html_for_trial(matrix: dict[str, Any]) -> str:
    """Render the blueprint subset needed for structural browser validation."""
    trial = matrix["jspsych"]["trial_blueprint"]
    template = trial["stimulus_template"]
    payload = json.dumps(
        {
            "trial": trial,
            "choiceArchitectureMode": matrix["choice_architecture_mode"],
        },
        ensure_ascii=True,
        separators=(",", ":"),
    ).replace("<", "\\u003c")
    density_percent = float(template["stimulus_density"]) * 100.0

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PsychoSync stimulus validation</title>
<style>
  :root {{ color-scheme: light; font-family: Arial, sans-serif; }}
  body {{ margin: 0; padding: 24px; background: #ffffff; color: #171717; }}
  main {{ max-width: 760px; margin: auto; }}
  .choices {{
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 16px;
  }}
  button {{
    min-height: 44px;
    padding: 12px 16px;
    color: #111111;
    background: #ffffff;
    border: 2px solid #222222;
    border-radius: 4px;
    font-size: 16px;
  }}
  .single-column {{ grid-template-columns: 1fr; }}
  .density {{ height: 8px; background: #333333; width: {density_percent:.4f}%; }}
</style>
</head>
<body>
<main id="psychosync-root" data-renderer="local-blueprint-adapter">
  <h1 id="trial-title">Choice task</h1>
  <p id="trial-instructions">Review the available options and choose the one that best matches your response.</p>
  <div id="density-meter" class="density" aria-label="Stimulus density"></div>
  <div id="choices" class="choices"></div>
  <output id="trial-metadata"></output>
</main>
<script id="psychosync-trial-data" type="application/json">{payload}</script>
<script>
(() => {{
  "use strict";
  const data = JSON.parse(document.getElementById("psychosync-trial-data").textContent);
  const trial = data.trial;
  const template = trial.stimulus_template;
  const choices = document.getElementById("choices");
  if (template.layout === "single_column") choices.classList.add("single-column");
  for (const label of trial.choices) {{
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    choices.appendChild(button);
  }}
  document.getElementById("psychosync-root").dataset.architectureMode = data.choiceArchitectureMode;
  document.getElementById("trial-metadata").textContent = JSON.stringify({{
    density: template.stimulus_density,
    duration: trial.trial_duration
  }});
}})();
</script>
</body>
</html>"""


def _contrast_ratio(foreground: str, background: str) -> float:
    """Calculate WCAG relative-luminance contrast ratio for #RRGGBB colors."""
    def luminance(color: str) -> float:
        value = color.lstrip("#")
        if len(value) != 6:
            raise ValueError("Color must use #RRGGBB format.")
        channels = [
            int(value[index:index + 2], 16) / 255.0
            for index in (0, 2, 4)
        ]
        linear = [
            channel / 12.92
            if channel <= 0.04045
            else ((channel + 0.055) / 1.055) ** 2.4
            for channel in channels
        ]
        return (
            0.2126 * linear[0]
            + 0.7152 * linear[1]
            + 0.0722 * linear[2]
        )

    first, second = luminance(foreground), luminance(background)
    lighter, darker = max(first, second), min(first, second)
    return (lighter + 0.05) / (darker + 0.05)


@pytest.fixture(scope="module")
def browser() -> Iterator[Browser]:
    """Launch a headless Chromium instance for the module."""
    with sync_playwright() as playwright:
        instance = playwright.chromium.launch(headless=True)
        try:
            yield instance
        finally:
            instance.close()


@pytest.fixture
def page(browser: Browser) -> Iterator[Page]:
    """Provide an isolated page for each test."""
    instance = browser.new_page(viewport={"width": 1280, "height": 800})
    try:
        yield instance
    finally:
        instance.close()


def test_browser_renders_generated_trial_structure(page: Page) -> None:
    """Ensure the blueprint is represented in the browser DOM."""
    matrix = _matrix()
    page.set_content(_html_for_trial(matrix), wait_until="load")
    assert page.locator("#psychosync-root").count() == 1
    assert page.locator("#trial-title").inner_text() == "Choice task"
    expected = len(matrix["jspsych"]["trial_blueprint"]["choices"])
    assert page.locator("#choices button").count() == expected
    assert page.locator("#trial-metadata").inner_text()


def test_density_and_duration_parameters_stay_bounded() -> None:
    """Check the compiler's explicit engineering limits."""
    policy = _matrix()["adaptation_policy"]
    assert MIN_STIMULUS_DENSITY <= policy["stimulus_density"] <= MAX_STIMULUS_DENSITY
    assert MIN_TRIAL_DURATION_MS <= policy["trial_duration_ms"] <= MAX_TRIAL_DURATION_MS
    assert policy["choice_count"] == len(_matrix()["jspsych"]["trial_blueprint"]["choices"])


def test_rendered_contrast_meets_wcag_aa_for_normal_text(page: Page) -> None:
    """Check the normal-text contrast threshold and computed styles."""
    page.set_content(_html_for_trial(_matrix()), wait_until="load")
    colors = page.locator("#choices button").first.evaluate(
        """element => ({
            foreground: getComputedStyle(element).color,
            background: getComputedStyle(element).backgroundColor
        })"""
    )
    assert _contrast_ratio("#111111", "#ffffff") >= 4.5
    assert colors["foreground"] == "rgb(17, 17, 17)"
    assert colors["background"] == "rgb(255, 255, 255)"


def test_rendered_density_has_no_ceiling_violation(page: Page) -> None:
    """Check that rendered density respects the configured ceiling."""
    matrix = _matrix()
    page.set_content(_html_for_trial(matrix), wait_until="load")
    density = matrix["jspsych"]["trial_blueprint"]["stimulus_template"]["stimulus_density"]
    rendered_width = page.locator("#density-meter").evaluate(
        "element => parseFloat(getComputedStyle(element).width)"
    )
    container_width = page.locator("#psychosync-root").evaluate(
        "element => parseFloat(getComputedStyle(element).width)"
    )
    assert MIN_STIMULUS_DENSITY <= density <= MAX_STIMULUS_DENSITY
    assert rendered_width <= container_width * MAX_STIMULUS_DENSITY + 1.0
