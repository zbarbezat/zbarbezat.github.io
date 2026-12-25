"""Window to window: out of A's window, along the front of the house, in at B's. Only the curve between is filmed; each end is
the move that already exists, joined at HAND with the same place, speed and acceleration.   python3 -I flight/link.py  prints it"""
import json, math
F_ = "/Users/zak/src/site-redesign/flight/"
HAND = {"about": 54, "work": 54, "music": 54, "contact": 70}             # the frame of each existing move where the curve takes over
LAST = {"about": 95, "work": 95, "music": 95, "contact": 155}
M, OVER = 48, 4                                                          # length; the scenes swap in the middle over this many frames each way
def plan(a, b):
    end = []
    for r, back in ((a, True), (b, False)):
        fr = json.load(open(F_ + f"poses_{r}.json"))["frames"]; h = HAND[r]
        x = [[*q[0], q[1], q[2]] for q in fr[h - 3:h + 4]]
        v = [(x[6][i] - x[0][i]) / 6 for i in range(5)]; c = [(x[6][i] - 2 * x[3][i] + x[0][i]) / 9 for i in range(5)]
        end.append((x[3], [-q for q in v] if back else v, c))
    (p0, v0, c0), (p1, v1, c1) = end; T = M; out = []
    for n in range(M + 1):
        s = n / T; q = []
        for i in range(5):
            d = p1[i] - p0[i] - v0[i] * T - c0[i] * T * T / 2; e = (v1[i] - v0[i] - c0[i] * T) * T; f = (c1[i] - c0[i]) * T * T
            q.append(p0[i] + v0[i] * T * s + c0[i] * T * T / 2 * s * s + (10 * d - 4 * e + f / 2) * s ** 3 + (-15 * d + 7 * e - f) * s ** 4 + (6 * d - 3 * e + f / 2) * s ** 5)
        out.append(q)
    return out
def state(room, k):
    """how open that room's window is, k frames from its join: it closes behind the camera and is shut before the scenes swap"""
    t0 = HAND[room] / LAST[room]; L = M / 2 - OVER; x = min(1, k / L); c = L / LAST[room] / t0
    return t0 * (1 - x) ** 2 * (1 + (2 - c) * x)
if __name__ == "__main__":
    P = json.load(open(F_ + "poses_about.json")); o, x = P["out"], P["ax"]; C = P["target"]
    R = ["work", "about", "music", "contact"]
    for i, a in enumerate(R):
        for b in R[i + 1:]:
            q = plan(a, b); d = [[sum((p[j] - C[j]) * w[j] for j in range(3)) for w in (o, x)] + [p[2]] for p in q]
            print(a, b, "out %.1f..%.1f" % (min(e[0] for e in d), max(e[0] for e in d)), "along %.1f..%.1f" % (min(e[1] for e in d), max(e[1] for e in d)), "height %.1f..%.1f" % (min(e[2] for e in d), max(e[2] for e in d)), "yaw %.0f..%.0f" % (math.degrees(min(p[3] for p in q)), math.degrees(max(p[3] for p in q))), "fastest step %.2f m" % max(math.dist(q[n][:3], q[n + 1][:3]) for n in range(M)))
