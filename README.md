# OpenCloak

Real-time HSV invisibility cloak compositor with hue-wrap support (great for red cloaks), morphological cleanup, and feathered Gaussian alpha blending.

## Improvements in v2.0

- Fixed syntax error in FPS callback, bitwise `cv2.waitKey` bug, and float `waitKey` delay
- Single reusable `VideoCapture` handle (press `b` anytime to refresh background, `q` to quit)
- Hue wraparound support (`h_min > h_max`) for red cloaks
- Preallocated morphological kernel (`MORPH_OPEN` + `MORPH_CLOSE` + `dilate`) + feathered float32 alpha blending for smooth edges
- Pure Python core (`opencloak/`) with offline unit tests

## Usage

```bash
uv sync --extra cv
python3 scripts/main.py --camera 0 --fps 30 --feather 11
```

## Verification

```bash
python3 -m unittest discover -s tests -v
bash scripts/verify.sh
```

## License

MIT — see [LICENSE](LICENSE).
