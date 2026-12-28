"""Benchmark 10 bang cho raielab. Chay: python3 benchmarks/bench.py"""
import sys
import time
from fractions import Fraction
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from raielab import (
    DEFENSES,
    SCENARIOS,
    boundary_escape,
    capability_census,
    common_mode_failure,
    defense_census,
    defense_removal_cost,
    delimiter_guess,
    ipc_exposure,
    min_covers,
    objective_census,
    pareto_cost_coverage,
    shadow_log_hit,
    tenant_collision,
    toctou_success,
    unique_blockers,
)


def pct(fr):
    return f"{float(fr) * 100:.2f}%"


def main():
    t0 = time.time()

    print("== 1. Census tap con defense (kich thuoc -> so tap chan du 7) ==")
    _, full_by_size = defense_census()
    for size in sorted(full_by_size):
        print(f"  size {size}: {full_by_size[size]} tap")
    print(f"  tong chan du: {sum(full_by_size.values())}/128")

    print("== 2. Min cover ==")
    for m in min_covers():
        print("  " + ", ".join(DEFENSES[d] for d in m))

    print("== 3. Defense chan tung scenario ==")
    for s, ds in unique_blockers().items():
        print(f"  {SCENARIOS[s]}: {[DEFENSES[d] for d in ds]}")

    print("== 4. Pareto chi phi / scenario chan ==")
    for cost, blocked, sub in pareto_cost_coverage():
        print(f"  cost {cost}: chan {blocked} bang {[DEFENSES[d] for d in sub]}")

    print("== 5. Census capability RAIE theo ngan sach ==")
    total, by_budget, minimal = capability_census()
    for k in sorted(by_budget):
        print(f"  budget {k}: {by_budget[k]}/{comb(8, k)} tap cho phep RAIE")
    print(f"  tong {total}/256, tap toi thieu: {len(minimal)}")

    print("== 6. Lot qua trust boundary B1-B4 ==")
    ps = [Fraction(1, 2), Fraction(1, 3), Fraction(1, 4), Fraction(1, 5)]
    print(f"  qua du 4 boundary: {boundary_escape(ps)} = {pct(boundary_escape(ps))}")
    for i in range(4):
        rest = ps[:i] + ps[i + 1:]
        print(f"  bo B{i + 1}: {boundary_escape(rest)} = {pct(boundary_escape(rest))}")

    print("== 7. Loi chung (common-mode) 7 lop, moi lop hong 1/10 ==")
    for q in (Fraction(0), Fraction(1, 100), Fraction(1, 20), Fraction(1, 10)):
        got = common_mode_failure([Fraction(1, 10)] * 7, q)
        print(f"  q={q}: P(moi lop hong) = {float(got):.3e}")

    print("== 8. Doan provenance delimiter (bang 36 ky tu, 1000 lan thu) ==")
    for length in range(2, 9):
        print(f"  L={length}: {pct(delimiter_guess(36, length, 1000))}")

    print("== 9. TOCTOU / tenant / shadow log / IPC ==")
    for act in (1, 3, 5, 9):
        print(f"  TOCTOU act_at={act}/10: {pct(toctou_success(10, act))}")
    for n in (5, 10, 12, 15, 20):
        print(f"  tenant pool100 n={n}: trung {pct(tenant_collision(100, n))}")
    for r in (10, 50, 100, 200):
        print(f"  shadow log doc {r}/1000 dong (10 dong bi mat): {pct(shadow_log_hit(1000, 10, r))}")
    for n in (5, 10, 20, 40):
        print(f"  IPC {n} component, lo 1/20 moi cai: {pct(ipc_exposure(n, Fraction(1, 20)))}")

    print("== 10. Objective va gia bo defense ==")
    per, hitting_all, min_size = objective_census()
    for t, ss in per.items():
        print(f"  T{t + 1}: {[SCENARIOS[s] for s in ss]}")
    print(f"  tap scenario cham du 5 objective: {hitting_all}/128, nho nhat {min_size}")
    for d, opened in defense_removal_cost().items():
        print(f"  bo {DEFENSES[d]}: mo lai {opened} scenario")

    print(f"\nTong thoi gian: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
