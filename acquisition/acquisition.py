"""Single acquisition of a multiplexed SAR ADC. SI units except clock cycles."""
from dataclasses import dataclass
from math import exp, isfinite, sqrt

LEVELS = 4096
CLOCK = 8e6
CAPS = (0, 100e-12, 1e-9, 10e-9, 100e-9)
TEMPS = range(-20, 101, 2)


@dataclass(frozen=True)
class Channel:
    temp: float
    bucket: float = 0.0
    switch: float = 1000.0
    hold: float = 20e-12

    def __post_init__(self):
        if not all(map(isfinite, (self.temp, self.bucket, self.switch, self.hold))):
            raise ValueError("use finite input values")
        if not -20 <= self.temp <= 100 or self.bucket < 0 or min(self.switch, self.hold) <= 0:
            raise ValueError("check temperature range and component values")

    @property
    def ntc(self):
        return 10000 * exp(3950 * (1 / (self.temp + 273.15) - 1 / 298.15))

    @property
    def target(self):
        """Settled fraction of the reference voltage."""
        return self.ntc / (10000 + self.ntc)

    def remaining(self, seconds):
        """Fraction of the previous-channel step left on the hold capacitor."""
        if not isfinite(seconds) or seconds < 0:
            raise ValueError("time must be finite and nonnegative")
        source = 10000 * self.target  # parallel combination of the divider
        if self.bucket == 0:
            return exp(-seconds / ((source + self.switch) * self.hold))

        # Pin capacitor starts settled. Hold voltage initially decays at rate b.
        a = 1 / (source * self.bucket)
        b = 1 / (self.switch * self.hold)
        c = 1 / (self.switch * self.bucket)
        total = a + b + c
        fast = (total + sqrt((a - b)**2 + c * (2 * (a + b) + c))) / 2
        slow = a * b / fast  # avoid cancellation when poles are far apart
        weight = (b - slow) / (fast - slow)
        return weight * exp(-fast * seconds) + (1 - weight) * exp(-slow * seconds)

    def error(self, cycles, previous):
        """Signed analog error in ideal LSBs. Previous is a fraction of Vref."""
        if not 0 <= previous <= 1:
            raise ValueError("previous channel must be in [0, 1]")
        return LEVELS * (previous - self.target) * self.remaining(cycles / CLOCK)

    def worst(self, cycles):
        return abs(self.error(cycles, 0 if self.target >= 0.5 else 1))

    def minimum(self):
        """First integer acquisition length meeting the half-LSB budget."""
        lo, hi = 0, 1
        while self.worst(hi) > 0.5:
            hi *= 2
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if self.worst(mid) > 0.5:
                lo = mid
            else:
                hi = mid
        return hi


if __name__ == "__main__":
    print("pin_pF  worst_C  cycles  time_us  peak_LSB_at_16")
    for cap in CAPS:
        channels = [Channel(t, cap) for t in TEMPS]
        limiting = max(channels, key=lambda ch: (ch.minimum(), ch.worst(ch.minimum())))
        ticks, temp = limiting.minimum(), limiting.temp
        peak = max(ch.worst(16) for ch in channels)
        print(f"{cap * 1e12:6.0f}  {temp:7}  {ticks:6}  {ticks * 1e6 / CLOCK:7.3f}  {peak:14.4f}")
