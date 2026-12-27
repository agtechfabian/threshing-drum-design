# Gripper threshing drum for the Vector 410

A design study of a threshing drum with grippers between the rasp bars, sized for the Rostselmash Vector 410 combine harvester.

It develops my bachelor diploma project at S. Seifullin Kazakh Agrotechnical Research University (Astana, 2026): *Improving the efficiency of mechanized grain harvesting in Asyl-Tukym LLP, Tselinograd district, Akmola region, by developing a threshing drum for the Vector-410 combine*.

**Status:** recalculated version, 2026/27. This is a paper design. The drum has not been built or tested, so this repository makes no claim about grain losses, yield or fuel savings.

![Layout sketch](drawings/layout-sketch.svg)

## The idea

A normal drum hits the crop with rasp bars. Here, three rows of grippers sit between six rasp bars and reach 20 mm further out. They are meant to pull the crop in and bring it up to drum speed, so that it passes the concave in a thinner, more even layer.

The gripper concept is not mine. It is described in Russian patent [RU 2371904 C2](https://patenton.ru/patent/RU2371904C2/en) (Damman, Shpekamp, Roderfeld, 2009). My work is the adaptation to the Vector 410: sizing, speed, power and shaft strength.

## Results

| Quantity | Value |
| --- | --- |
| Diameter over grippers / over rasp bars | 800 mm / 760 mm |
| Length | 1,180 mm |
| Speed | 754 rpm |
| Rasp bar speed / gripper tip speed | 30.0 m/s / 31.6 m/s |
| Peak power at 15 c/ha (1.5 t/ha), the planned farm yield | 7.5 kW |
| Peak power at 40 c/ha (4 t/ha), the heaviest case | 19.4 kW |
| Power used for the shaft check | 22 kW |
| Shaft, 40X steel | 74 mm |
| Fatigue safety factor (required: 1.5) | 2.3 to 2.5 |

The diameter and length match the published [Vector 410 data](https://en.rostselmash.com/products/combine/vector-410-425/), and the speed is inside its 335 to 1,050 rpm range.

## Drawings

![Assembly drawing](drawings/assembly-2026-27.png)

- Assembly: [PDF](drawings/assembly-2026-27.pdf), [DXF](drawings/assembly-2026-27.dxf)
- Shaft: [PDF](drawings/shaft-2026-27.pdf), [DXF](drawings/shaft-2026-27.dxf)

The sheets are generated from the same numbers as the calculation. They are layout drawings, not manufacturing drawings: tolerances, surface finish and the disk connections are not specified.

## Limits of the design

- **High yields:** the crop feed per metre of rasp bar is 0.34 kg/s at 15 c/ha, inside the textbook limit of 0.25 to 0.35. It reaches 0.45 at 20 c/ha and 0.90 at 40 c/ha, so heavy crops need testing or more bars.
- **Concave gap:** the grippers reach 20 mm beyond the bars, so the gap at the bars is always more than 20 mm. The effect on threshing quality is unknown.
- **Resonance:** with a 600 kg drum, the estimated critical speed is 1,037 rpm. That is above the 754 rpm working speed but just below the machine's 1,050 rpm maximum. The real drum mass must be confirmed.
- **Belt pulley:** its diameter is assumed to be 200 to 400 mm.

## Run it

Python 3.9 or newer is enough. The tests also need `pytest`.

```
python design.py
python sketch.py
python -m pip install pytest
python -m pytest
```

To draw the sheets again:

```
python -m pip install ezdxf matplotlib pymupdf
python drawings/make_drawings.py
```

## Files

- `design.py`: all calculations
- `test_design.py`: checks on speed, power, feed and shaft strength
- `sketch.py`: draws the layout sketch
- `docs/assumptions.md`: where each input comes from
- `docs/changes.md`: what changed from the 2026 diploma project
- `drawings/`: layout sketch, assembly and shaft sheets, and the script that draws them

The recalculation, scripts and drawings were prepared with the help of an AI assistant (Claude).

## Author

Misigaro Fabian Massengo, BSc Agroengineering
