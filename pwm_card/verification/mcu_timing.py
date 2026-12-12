"""Ideal arithmetic only. Check the Rev 0.7 U3 net names and two STM32 HRTIM plans."""
from fractions import Fraction as F
from pathlib import Path
import csv

base = Path(__file__).resolve().parent
with (base / 'pins.csv').open(encoding='utf-8-sig') as f:
    pins = {int(p): net for r, p, net in csv.reader(f) if r == 'U3'}
assert len(pins) == 100
for indices, names in [
    ([12,93,34,65,66], 'HSE12 SYNC RUN CLK_SCL CLK_SDA'),
    ([26,27,28,29], 'CS_N SCLK MISO MOSI'),
    ([69,70,71,72,51,52], 'PWM1 PWM2 PWM3 PWM4 PWM5 PWM6'),
    ([15,16,17,18,20,21], 'FLT1 FLT2 FLT3 FLT4 FLT5 FLT6')]:
    assert [pins[i] for i in indices] == names.split()
print('Rev 0.7 U3: 100 pins, 21 selected nets match')

def deadtime(mhz, prescalers):
    # RM0440 Table 237 / RM0364 Table 85. Compare the closest valid 9-bit values.
    errors = []
    for n in range(201):
        target = n * 100
        choices = []
        for p in prescalers:
            tick = F(1000 * 2**p, 8 * mhz)
            value = min(511, round(target/tick))
            choices.append(abs(value*tick - target))
        errors.append(min(choices))
    print(mhz, 'MHz', list(prescalers), 'exact', errors.count(0), '/201',
          'max error (ns)', float(max(errors)))
    return errors

assert not any(deadtime(160, [6]))
assert max(deadtime(144, [6])) == F(200,9)
assert deadtime(144, range(8)).count(0) == 41
assert not any(deadtime(40, [4]))  # arithmetic hypothesis, APB use not qualified

for hz_clock, slopes in [(80_000_000,2),(36_000_000,1)]:
    errors=[]
    for hz in range(1000,2001):
        period=round(F(hz_clock,hz*slopes))
        assert 0 < period <= 65535
        errors.append(abs(F(hz_clock, period*slopes)-hz))
    print(hz_clock,'Hz, slopes',slopes,'max error (Hz)',float(max(errors)))

# Interval midpoints avoid ambiguous edge inclusion. Constant command for one cycle.
for p in [40000,26667,20000]:
    for percent in [25,50,75]:
        k=round(F(p*percent,100))
        tri=[min(2*i+1,4*p-2*i-1) for i in range(2*p)]
        a=[v<2*k for v in tri]
        b=[v>2*(p-k) for v in tri]
        assert sum(a)==sum(b)==2*k and b==a[p:]+a[:p]
        assert sum(x and y for x,y in zip(a,b))==max(0,4*k-2*p)
print('G474 ideal S1/S4: equal duty and 180 degrees, 9 cases passed')

# Exact nominal ratios only. No register image or lock dynamics implied.
assert F(12000000,3)*80/2==160000000
for f in [1000,1500,2000]:
    ticks=round(80000000/(2*f))
    print('requested Hz', f,'period',ticks,'actual Hz',80000000/(2*ticks),'REF cycles', 12e6*2*ticks/80e6)
