from math import isclose, pi

from design import Drum, crop_feed, feed_per_bar_metre, idle_power, shaft_check, threshing_power

D = Drum()


def test_speed_is_inside_the_machine_and_crop_ranges():
    assert 335 <= D.rpm <= 1050
    assert 30 <= D.bar_speed <= 32 and 30 <= D.tip_speed <= 32
    assert isclose(pi * D.bar_diameter * D.rpm / 60, D.bar_speed)


def test_thesis_feed_is_reproduced():
    assert isclose(crop_feed(0.4), 6.3648, rel_tol=1e-4)


def test_thesis_threshing_power_is_reproduced_at_42_m_s():
    assert isclose(threshing_power(Drum(bar_speed=42), 8.46), 37300, rel_tol=1e-3)


def test_idle_power_is_watts_not_kilowatts():
    old = Drum(tip_diameter=0.8, bar_diameter=0.8, length=1.35, bar_speed=42)
    assert isclose(idle_power(old), 873.4, rel_tol=1e-3)


def test_planned_farm_yield_is_within_the_feed_limit_on_average():
    assert feed_per_bar_metre(D, crop_feed(0.15)) <= 0.35


def test_shaft_power_covers_the_heaviest_case():
    assert threshing_power(D, 1.33 * crop_feed(0.4)) + idle_power(D) <= 22000


def test_74_mm_shaft_passes_and_36_mm_shaft_fails():
    assert shaft_check(D, pulley=0.2)["ok"]
    assert not shaft_check(Drum(shaft_mm=36), pulley=0.4)["ok"]
    assert shaft_check(D)["critical_rpm"] > D.rpm
