# Inputs and where they come from

| Input | Value | Source |
| --- | --- | --- |
| Drum diameter and length | 800 mm, 1,180 mm | [Rostselmash](https://en.rostselmash.com/products/combine/vector-410-425/) |
| Speed range of the machine | 335 to 1,050 rpm | Rostselmash, same page |
| Rasp bar circle | 760 mm | Scaled from the diploma drawing, where the grippers reach about 5% further than the bars |
| Rasp bars and gripper rows | 6 and 3 | Diploma assembly drawing |
| Bar speed | 30 m/s | Diploma project: 30 to 32 m/s for grain at 12 to 17% moisture |
| Header width, working speed | 6 m, 1.3 m/s | Diploma project |
| Straw to grain ratio, share collected | 1.3, 0.8 | Diploma project |
| Peak feed factor | 1.33 | Diploma project |
| Rubbing coefficient | 0.6 | Diploma project |
| Bearing and air-drag coefficients | 0.3 N·m, 0.0008 N·m·s² | Diploma project, for a 0.8 m by 1.485 m test drum |
| Feed limit per metre of bar | 0.25 to 0.35 kg/s | Diploma project |
| Shaft layout | 327 + 640 + 640 mm | Diploma project |
| Shaft seats | 60 mm at the bearings, 50 mm at the pulley | Chosen here. Fatigue safety is 3.1 and 3.8, without the keyway |
| Bearings | 6312, 60 × 130 × 31 mm | Chosen here to fix the seat length. Bearing life is not checked |
| Drum mass | 600 kg | Diploma drawing of a larger drum, used as an upper bound |
| Belt pulley diameter | 200 to 400 mm | Assumption, to be confirmed |
| Fatigue limit | 0.4 × 980 MPa | Low end of the diploma project's 0.4 to 0.5 range |

## How the shaft check is kept cautious

- Belt pull, crop force and drum weight are added in the same plane.
- The full drum weight acts at mid-span.
- The strength of the drum shell is ignored in the critical speed.

Keyways, bearing seats, shock loads and imbalance are not included.

## Rule that is not met

The diploma project gives 4.5 to 7.5 ms between bar impacts. Six bars at 30 m/s give 13.3 ms. That range belongs to a drum without grippers, and meeting it at this diameter would need at least 11 bars.
