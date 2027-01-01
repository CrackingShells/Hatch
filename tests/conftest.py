"""Settings every test shares."""

from hypothesis import settings

# Guards check what the code answers. Hypothesis also fails an example slower than
# 200 ms, which happens to correct code when the machine is busy. Built on the
# profile in use, so CI keeps Hypothesis's own.
settings.register_profile("hatch", settings(), deadline=None)
settings.load_profile("hatch")
