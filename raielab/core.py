"""Census exact cho bao mat mobile AI agent / defense-in-depth.

Tu hinh thuc hoa tu abstract arXiv:2612.40648. Cac ma tran incidence
(scenario x defense, scenario x objective) la do choi tu dinh nghia cua
lab nay, KHONG phai cua bai goc (abstract chi cho so luong 4 trust
boundary, 5 objective, 7 scenario, 7 defense va vai vi du ten).
Exact bang Fraction o moi cho co the.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb

SCENARIOS = (
    "prompt-injection",
    "notification-injection",
    "exposed-local-component",
    "unauthenticated-ipc",
    "plaintext-shadow-log",
    "gui-toctou",
    "broken-tenant-isolation",
)
DEFENSES = (
    "least-privilege",
    "provenance-delimiters",
    "hardware-isolation",
    "anonymous-cloud-metering",
    "ipc-authentication",
    "log-redaction",
    "gui-confirmation",
)
# BLOCKS[d] = tap scenario ma defense d chan duoc (do choi tu dinh nghia).
BLOCKS = (
    frozenset({0, 2, 3}),
    frozenset({0, 1}),
    frozenset({2, 3}),
    frozenset({6}),
    frozenset({2, 3}),
    frozenset({4}),
    frozenset({0, 1, 5}),
)
# OBJECTIVES[s] = tap objective T1..T5 ma scenario s cham toi (do choi).
OBJECTIVES = (
    frozenset({0, 1}),
    frozenset({0, 1}),
    frozenset({1, 2}),
    frozenset({1, 2, 3}),
    frozenset({3}),
    frozenset({0, 2}),
    frozenset({3, 4}),
)
# Chi phi trien khai do choi theo defense.
COSTS = (3, 1, 5, 2, 2, 1, 2)

CAPABILITIES = (
    "read-screen",
    "read-notifications",
    "read-clipboard",
    "inject-touch",
    "inject-text",
    "network",
    "files",
    "settings",
)
_READ = frozenset({0, 1, 2})
_INJECT = frozenset({3, 4})


def covered_scenarios(defense_subset):
    out = set()
    for d in defense_subset:
        out |= BLOCKS[d]
    return frozenset(out)


def defense_census():
    """Census 128 tap con defense: phan phoi (kich thuoc, so scenario chan)."""
    dist = Counter()
    full_by_size = Counter()
    for mask in range(1 << len(DEFENSES)):
        sub = [d for d in range(len(DEFENSES)) if mask >> d & 1]
        c = len(covered_scenarios(sub))
        dist[(len(sub), c)] += 1
        if c == len(SCENARIOS):
            full_by_size[len(sub)] += 1
    return dist, full_by_size


def min_covers():
    """Moi tap defense nho nhat chan du 7 scenario."""
    full = []
    for mask in range(1 << len(DEFENSES)):
        sub = tuple(d for d in range(len(DEFENSES)) if mask >> d & 1)
        if len(covered_scenarios(sub)) == len(SCENARIOS):
            full.append(sub)
    if not full:
        return []
    m = min(len(f) for f in full)
    return [f for f in full if len(f) == m]


def unique_blockers():
    """Scenario -> danh sach defense chan duoc no; scenario 1 defense la diem chet."""
    return {
        s: tuple(d for d in range(len(DEFENSES)) if s in BLOCKS[d])
        for s in range(len(SCENARIOS))
    }


def pareto_cost_coverage():
    """Bien Pareto (chi phi, so scenario chan) tren 128 tap con, kem vi du dat."""
    pts = []
    for mask in range(1 << len(DEFENSES)):
        sub = tuple(d for d in range(len(DEFENSES)) if mask >> d & 1)
        pts.append((sum(COSTS[d] for d in sub), len(covered_scenarios(sub)), sub))
    frontier = {}
    for cost, blocked, sub in pts:
        dominated = any(
            c2 <= cost and b2 >= blocked and (c2 < cost or b2 > blocked)
            for c2, b2, _ in pts
        )
        if not dominated and (cost, blocked) not in frontier:
            frontier[(cost, blocked)] = sub
    return sorted((c, b, s) for (c, b), s in frontier.items())


def raie_enabling(cap_subset):
    """RAIE can vua doc duoc ngu canh vua tiem duoc hanh dong."""
    caps = set(cap_subset)
    return bool(caps & _READ) and bool(caps & _INJECT)


def capability_census():
    """Census 256 tap con capability: bao nhieu tap cho phep RAIE, theo ngan sach."""
    total = 0
    by_budget = {}
    minimal = []
    for mask in range(1 << len(CAPABILITIES)):
        sub = tuple(i for i in range(len(CAPABILITIES)) if mask >> i & 1)
        if raie_enabling(sub):
            total += 1
            by_budget[len(sub)] = by_budget.get(len(sub), 0) + 1
            if all(
                not raie_enabling(tuple(i for i in sub if i != j)) for j in sub
            ):
                minimal.append(sub)
    return total, by_budget, minimal


def boundary_escape(catch_probs):
    """Xac suat duong tan cong lot qua moi trust boundary da di qua."""
    esc = Fraction(1)
    for p in catch_probs:
        esc *= 1 - p
    return esc


def common_mode_failure(layer_fail_probs, common_q):
    """P(moi lop deu hong) khi co loi chung q (cung model/cung nha cung cap)."""
    indep = Fraction(1)
    for p in layer_fail_probs:
        indep *= p
    return common_q + (1 - common_q) * indep


def delimiter_guess(alphabet, length, attempts):
    """P(doan trung provenance delimiter ngau nhien trong `attempts` lan thu."""
    single = Fraction(1, alphabet ** length)
    return 1 - (1 - single) ** attempts


def toctou_success(window, act_at):
    """Swap UI tai thoi diem deu trong cua so; agent hanh dong tai act_at.

    P(swap xay ra truoc khi hanh dong) = act_at / window (act_at <= window).
    """
    if act_at >= window:
        return Fraction(1)
    return Fraction(act_at, window)


def tenant_collision(pool, tenants):
    """P(hai tenant trung slot cloud) exact kieu sinh nhat."""
    no_collision = Fraction(1)
    for i in range(tenants):
        no_collision *= Fraction(pool - i, pool)
    return 1 - no_collision


def shadow_log_hit(total_lines, secret_lines, read_lines):
    """P(doc read_lines dong ngau nhien cham it nhat mot dong chua bi mat)."""
    if read_lines > total_lines - secret_lines:
        return Fraction(1)
    return 1 - Fraction(
        comb(total_lines - secret_lines, read_lines),
        comb(total_lines, read_lines),
    )


def objective_census():
    """Moi objective bi scenario nao cham; tap scenario cham du 5 objective."""
    per_objective = {
        t: tuple(s for s in range(len(SCENARIOS)) if t in OBJECTIVES[s])
        for t in range(5)
    }
    hitting_all = 0
    min_size = None
    for mask in range(1 << len(SCENARIOS)):
        sub = [s for s in range(len(SCENARIOS)) if mask >> s & 1]
        hit = set()
        for s in sub:
            hit |= OBJECTIVES[s]
        if len(hit) == 5:
            hitting_all += 1
            if min_size is None or len(sub) < min_size:
                min_size = len(sub)
    return per_objective, hitting_all, min_size


def ipc_exposure(components, exposed_prob):
    """P(it nhat mot component cuc bo lo) voi n component doc lap."""
    return 1 - (1 - exposed_prob) ** components


def defense_removal_cost():
    """Bo tung defense khoi tap du 7 lop: so scenario mo lai."""
    full = covered_scenarios(range(len(DEFENSES)))
    return {
        d: len(full - covered_scenarios([x for x in range(len(DEFENSES)) if x != d]))
        for d in range(len(DEFENSES))
    }
