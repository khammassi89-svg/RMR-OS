"""Credits for both versions of a film: python3 cost.py MINUTES [CREDITS_PER_15S]"""
import sys

minutes = float(sys.argv[1])
rate = float(sys.argv[2]) if len(sys.argv) > 2 else 7.5
full = minutes * 60 / 15 * rate
for name, share in (("A, all video", 1), ("B, half images", 0.5)):
    c = full * share
    print(f"{name}: {c:g} credits, {c * 1.5:g} with 50% retakes (about ${c * 1.5 * 0.025:.2f} on the yearly Plus plan)")
