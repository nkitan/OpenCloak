---
title: OpenCloak Architecture
description: Separation of pure HSV mask math and OpenCV camera loop.
status: accepted
owner: nkitan
updated: 2026-12-22
tags: [architecture, python, opencv]
source_of_truth_for: app-architecture
---

# Architecture

- `opencloak/mask.py`: Pure, zero-dependency `HsvRange` validation, hue-wrap splitting, FPS delay clamping, alpha weight computation, and RGB→HSV conversion.
- `scripts/main.py`: CLI entry point using a single OpenCV capture loop with Gaussian-feathered alpha compositing.
- `tests/test_mask.py`: Fast offline unit tests.
