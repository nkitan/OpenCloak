# AGENTS.md

Operational and engineering standards for OpenCloak.

- **Toolchain**: `uv` (Python >= 3.11) via `pyproject.toml`.
- **Commands**: `python3 -m unittest discover -s tests -v`, `bash scripts/verify.sh`.
- **Architecture**: Pure HSV/compositing helpers live in `opencloak/`; camera UI lives in `scripts/main.py`.
- **Git**: Conventional Commits (`<= 50` chars, imperative, no AI `Co-authored-by`).
