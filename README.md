# Vertical blind hanger – 3D-printable replacement

Replacement hanger for vertical blinds. The original part is no longer available, so I reverse-engineered it from an original and checked every dimension with calipers. A part printed from `vertical-blind-hanger.stl` has been installed and fits.

![Top view with main dimensions](drawing.png)

## Files

| File | What it is |
|---|---|
| `vertical-blind-hanger.stl` | Ready-to-print part (the tested version) |
| `vertical_blind_hanger.py` | Parametric Python script that generates the STL |
| `drawing.png` | Top view with main dimensions |

## Main dimensions (mm)

| Feature | Value |
|---|---|
| Total length | 51.35 |
| Body width | 6.0 |
| Thickness | 4.6 |
| Head width | 10.05 |
| Fork gap / depth | 6.45 / 10.0 |
| Arm width | 1.8 |
| Pins: diameter / gap between tips | 2.82 / 3.23 |

## Adjust it to your blinds

Your blinds may differ slightly. The head, fork, pins and thickness are parametric:

1. Install the requirements: `pip install numpy shapely trimesh manifold3d`
2. Open `vertical_blind_hanger.py` and change the values in the `PARAMETERS` block (e.g. `FORK_GAP`, `PIN_D`, `PIN_GAP`, `T`).
3. Run `python3 vertical_blind_hanger.py`. This writes a new `vertical-blind-hanger.stl`.

With the default values, the script reproduces the tested part (deviation below 0.05 mm). The body and hook come from the original part's outline and are not parametric.

## Printing

Print the part lying flat. I will add the settings of the tested print later.

## Contributing

Did it fit your blinds, or did you need other values? Open an issue with your measurements or a photo. Pull requests are welcome.

## License

MIT – see [LICENSE](LICENSE).

Made by Andreas Leinweber – metrology & additive manufacturing, Switzerland.
