"""Recalculated design of a gripper threshing drum for the Vector 410.

Units are SI unless a name says otherwise. This is a paper design: the drum has
not been built or tested. See docs/assumptions.md for the source of each input.
Run:  python design.py
"""
from dataclasses import dataclass
from math import pi, sqrt

G = 9.81


@dataclass(frozen=True)
class Drum:
    tip_diameter: float = 0.80      # m, over the gripper tips (Vector 410 drum envelope)
    bar_diameter: float = 0.76      # m, over the rasp bars
    length: float = 1.18            # m, Vector 410 drum length
    bars: int = 6
    bar_speed: float = 30.0         # m/s, low end of the 30-32 m/s range for grain
    shaft_mm: float = 74.0
    mass: float = 600.0             # kg, upper bound: drawing value for the larger 2026 drum

    @property
    def omega(self):                # rad/s
        return 2 * self.bar_speed / self.bar_diameter

    @property
    def rpm(self):
        return self.omega * 30 / pi

    @property
    def tip_speed(self):            # m/s
        return self.omega * self.tip_diameter / 2


def crop_feed(grain_yield, width=6.0, speed=1.3, straw_ratio=1.3, collected=0.8):
    """Crop mass entering the thresher, kg/s. grain_yield in kg/m2 (0.1 = 10 c/ha)."""
    return width * speed * grain_yield * (1 + straw_ratio * collected)


def feed_per_bar_metre(drum, feed):
    """kg/s per metre of rasp bar. Textbook limit used in the thesis: 0.25-0.35."""
    return feed / (drum.length * drum.bars)


def idle_power(drum, a=0.3, b0=0.8e-3, d0=0.8, l0=1.485):
    """Bearing and air-drag power, W."""
    b1 = b0 * (drum.tip_diameter / d0) ** 2 * drum.length / l0
    return a * drum.omega + b1 * drum.omega**3


def threshing_power(drum, feed, rubbing=0.6):
    """Power to accelerate and rub the crop, W."""
    return feed * drum.bar_speed**2 / (1 - rubbing)


def shaft_check(drum, power=22000.0, pulley=0.30, a=327.0, b=640.0, c=640.0,
                sigma_u=980.0, n_required=1.5):
    """Static and fatigue check. Lengths in mm, stresses in MPa.

    Belt pull, crop force and drum weight are all added in one plane and the
    weight acts at mid-span. Both choices overestimate the bending moment.
    """
    torque = power / drum.omega                                  # N m
    belt = 2 * torque / pulley                                   # N
    centre = 2 * torque / drum.bar_diameter + drum.mass * G      # N
    span = b + c
    m_bearing = belt * a                                         # N mm
    m_centre = centre * b * c / span + belt * a * c / span       # N mm, signs ignored
    m = max(m_bearing, m_centre)
    w = pi * drum.shaft_mm**3 / 32
    sigma, tau = m / w, torque * 1000 / (2 * w)
    # Fatigue: low end of the 0.4-0.5 range, thesis factors, higher K_sigma
    s1 = 0.4 * sigma_u
    t1 = 0.58 * s1
    k_s, k_t = 1.3 / 0.53 + 0.15, 2.5 / 0.53 + 0.15
    n_s, n_t = s1 / (k_s * sigma), t1 / (k_t * tau + 0.1 * tau)
    n = n_s * n_t / sqrt(n_s**2 + n_t**2)
    # First bending critical speed, drum treated as a point mass on a bare shaft
    i = pi * drum.shaft_mm**4 / 64
    sag = drum.mass * G * span**3 / (48 * 2.1e5 * i)             # mm
    critical = sqrt(G * 1000 / sag) * 30 / pi
    return dict(torque=torque, belt=belt, sigma=sigma, tau=tau, safety=n,
                ok=n >= n_required, critical_rpm=critical)


def report(drum=Drum()):
    print(f"Drum: {drum.tip_diameter*1000:.0f} mm over grippers, {drum.bar_diameter*1000:.0f} mm "
          f"over {drum.bars} bars, {drum.length*1000:.0f} mm long")
    print(f"Speed: {drum.rpm:.0f} rpm, bars {drum.bar_speed:.1f} m/s, gripper tips {drum.tip_speed:.1f} m/s")
    print(f"Time between bar impacts: {pi*drum.bar_diameter/(drum.bars*drum.bar_speed)*1000:.1f} ms")
    print(f"Idle power: {idle_power(drum)/1000:.2f} kW\n")
    print("Yield c/ha  feed kg/s  kg/s per m bar  at peak (x1.33)  peak power kW")
    for y in (0.11, 0.15, 0.20, 0.40):
        q = crop_feed(y)
        p = (threshing_power(drum, 1.33 * q) + idle_power(drum)) / 1000
        print(f"{y*100:>10.0f}{q:>11.2f}{feed_per_bar_metre(drum, q):>16.2f}"
              f"{feed_per_bar_metre(drum, 1.33*q):>17.2f}{p:>15.1f}")
    print("\nShaft, 40X steel, 74 mm, 22 kW, 600 kg drum")
    for d in (0.2, 0.3, 0.4):
        s = shaft_check(drum, pulley=d)
        print(f"  pulley {d*1000:.0f} mm: torque {s['torque']:.0f} N m, belt {s['belt']:.0f} N, bending "
              f"{s['sigma']:.0f} MPa, fatigue safety {s['safety']:.1f}, critical speed {s['critical_rpm']:.0f} rpm")


if __name__ == "__main__":
    report()
