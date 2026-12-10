"""Ride check: python bounce/run.py bounce/scenes/ridetest.py --fps 24 --sheet-only  (side view + 3/4 view of one ride)"""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, shots as C, use as U  # noqa


def build():
    S = anim.Scene("ridetest", duration=3.0, set_name="park")
    leo = S.actor("leo", avatar="red", x=-14.0, y=0.5, yaw=-90)
    U.ride(S, leo, 0.2, 2.8, 12.0, 0.5)
    C.shot(S, 0.0, leo, size="wide", height="chest", az=-90, move="hold", follow=True)
    C.shot(S, 1.5, leo, size="wide", height="chest", az=-35, move="hold", follow=True)
    return S
