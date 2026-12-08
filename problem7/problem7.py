import datetime

# ------------------------------------------------------------------ utilities

def load_R(fileName):
    tuples = []
    with open(fileName) as f:
        for line in f:
            parts = line.split()
            if len(parts) == 2:
                tuples.append((int(parts[0]), int(parts[1])))
    return tuples


def join_hash(R1, R2):
    map = {}  # h, the hashmap
    result_tuples = []

    # hash tuples of R2 using keys from attribute B
    for (b, c) in R2:
        if b not in map:
            map[b] = []
        map[b].append(c)

    for row in R1:
        b = row[-1]
        if b in map:
            for c in map[b]:
                result_tuples.append(row + (c,))

    return result_tuples


def log_size(label, rel, trace=None):
    # Record the size of an intermediate relation and hand it straight back,
    # so this can wrap any expression in place. trace=None is a no-op, which
    # keeps the timed runs free of measurement overhead.
    if trace is not None:
        trace.append((label, len(rel)))
    return rel


# ------------------------------------------------------------------ algorithm

def semijoin_forward(left, right):
    # keep tuples of right whose first value matches
    # the last value of some tuple in left
    keys = {t[-1] for t in left}
    return [t for t in right if t[0] in keys]


def semijoin_backward(left, right):
    # keep tuples of left whose last value matches
    # the first value of some tuple in right
    keys = {t[0] for t in right}
    return [t for t in left if t[-1] in keys]


def triangle_bag(R1, R2, R3, R4, trace=None):
    # q[{A1, A2, A3}] = R1 join R2 join R3 join pi_A3(R4)
    R3_set = set(R3)
    A3_R4 = {a3 for (a3, a4) in R4}

    # the width-2 step: at most N^2 tuples, and the only superlinear work
    R1R2 = log_size("R1 join R2 (pre-filter)", join_hash(R1, R2), trace)

    bag = []
    for (a1, a2, a3) in R1R2:
        if (a1, a3) in R3_set and a3 in A3_R4:  # O(1) checks
            bag.append((a1, a2, a3))
    return log_size("bag v1 (triangle)", bag, trace)


def ghw_join(query, trace=None):
    # R = [R1, ..., R10]
    # Phase 1: one relation per bag
    bags = [triangle_bag(query[0], query[1], query[2], query[3], trace)]  # v1 = {A1,A2,A3}
    for i in range(3, 10):  # v2..v8
        bags.append(query[i])

    # Phase 2: Yannakakis on the path v1 - v2 - ... - v8
    n = len(bags)
    for i in range(0, n - 1):
        bags[i + 1] = log_size(f"semijoin fwd  v{i+1}->v{i+2}",
                               semijoin_forward(bags[i], bags[i + 1]), trace)
    for i in range(n - 1, 0, -1):
        bags[i - 1] = log_size(f"semijoin bwd  v{i+1}->v{i}",
                               semijoin_backward(bags[i - 1], bags[i]), trace)

    # Phase 3: cascade of joins. After the semijoin passes every bag is
    # globally consistent, so these partials stay bounded by |OUT|.
    result = log_size("join v1", bags[0], trace)
    for i in range(1, n):
        result = log_size(f"join v1..v{i+1}", join_hash(result, bags[i]), trace)

    return result

# ----------------------------------------------------------------- input data

DATA = "problem7/problem7_triangle_tail"
full_query = tuple(load_R(f"{DATA}/R{i}.txt") for i in range(1, 11))


# -------------------------------------------------------------- measurements

def measure(query, iterations):
    # one instrumented run for the sizes, then `iterations` clean runs for time
    trace = []
    out = ghw_join(query, trace)

    start_time_ghw = datetime.datetime.now()
    for _ in range(iterations):
        ghw_join(query)
    end_time_ghw = datetime.datetime.now()
    elapsed = (end_time_ghw - start_time_ghw).total_seconds() / iterations

    return out, trace, elapsed


def step_table(trace, N):
    lines = [f"{'step':<28}{'size':>12}{'/N':>10}{'/N^2':>10}", "-" * 60]
    for label, size in trace:
        lines.append(f"{label:<28}{size:>12,}{size / N:>10.2f}{size / N ** 2:>10.4f}")
    peak = max(size for _, size in trace)
    lines.append("-" * 60)
    lines.append(f"{'peak intermediate':<28}{peak:>12,}"
                 f"{peak / N:>10.2f}{peak / N ** 2:>10.4f}")
    return lines, peak


SWEEP = [50, 100, 200, 500]
report = []
summary = []

for N in SWEEP:
    query = tuple(R[:N] for R in full_query)
    # more repetitions at small N, where a single run is too fast to time
    iterations = max(3, min(100, 2_000_000 // (N * N)))

    out, trace, elapsed = measure(query, iterations)
    lines, peak = step_table(trace, N)

    report.append(f"\n=== N = {N}  (iterations = {iterations}) ===")
    report.append(f"|OUT| = {len(out):,}   N^2 = {N ** 2:,}   "
                  f"N^2+|OUT| = {N ** 2 + len(out):,}")
    report.extend(lines)
    report.append(f"measured: {elapsed:.6f} s/run")

    summary.append((N, peak, len(out), elapsed))

ghw_results = out  # full-size result, from the last sweep point

# Flat ns/unit means the run time really is tracking O(N^2 + OUT).
report.append("\n=== sweep summary ===")
report.append(f"{'N':>6}{'peak':>12}{'|OUT|':>12}{'N^2+|OUT|':>14}"
              f"{'seconds':>12}{'ns/unit':>10}")
report.append("-" * 66)
for N, peak, nout, elapsed in summary:
    units = N ** 2 + nout
    report.append(f"{N:>6}{peak:>12,}{nout:>12,}{units:>14,}"
                  f"{elapsed:>12.6f}{elapsed / units * 1e9:>10.1f}")

# Doubling N should roughly quadruple the time if the N^2 term dominates.
report.append("\n=== growth between consecutive N ===")
report.append(f"{'N ratio':>10}{'time ratio':>12}{'N^2 ratio':>12}{'units ratio':>14}")
report.append("-" * 48)
for (N0, _, o0, t0), (N1, _, o1, t1) in zip(summary, summary[1:]):
    u0, u1 = N0 ** 2 + o0, N1 ** 2 + o1
    report.append(f"{N1 / N0:>10.1f}{t1 / max(t0, 1e-9):>12.2f}"
                  f"{(N1 / N0) ** 2:>12.2f}{u1 / u0:>14.2f}")

text = "\n".join(report)
print(text)

with open("problem7/problem7-results.txt", "a", encoding="utf-8") as f:
    f.write(f"Run at {datetime.datetime.now():%Y-%m-%d %H:%M:%S}\n")
    f.write(text + "\n")
    f.write("-" * 40 + "\n")


# -------------------------------------------------------------------------------------------------
# Fractional Hypertree Join

def fractional_hypertree_join(query):
    # First 3 relations form a cycle/triangle, so separate that from the rest of the relations chains off the cycle
    R1, R2, R3 = query[:3]
    tail = query[3:]

    # Remove rows that can't join all the way through R10.
    for i in range(len(tail) - 2, -1, -1):
        tail[i] = semijoin_backward(tail[i], tail[i + 1])

    filtered_A3 = set()
    for a3, a4 in tail[0]:
        filtered_A3.add(a3)

    # Prepare R2 for lookups during the triangle join
    # R2 map keyed by A2, used with A2 from R1 to find candidate A3 values and their counts.
    map_R2 = {}
    for a2, a3 in R2:
        if a3 in filtered_A3:
            if a2 not in map_R2:
                map_R2[a2] = {}
            map_R2[a2][a3] = map_R2[a2].get(a3, 0) + 1

    # Prepare R3 for lookups during the triangle join
    # R3 map keyed by A1, used with A1 from R1 to find candidate A3 values and their counts.
    map_R3 = {}
    for a1, a3 in R3:
        if a3 in filtered_A3:
            if a1 not in map_R3:
                map_R3[a1] = {}
            map_R3[a1][a3] = map_R3[a1].get(a3, 0) + 1

    # Count each (A1, A2) pair in R1.
    # Do this so it is known how many duplicates exist later on
    counts_R1 = {}
    for row in R1:
        counts_R1[row] = counts_R1.get(row, 0) + 1

    # Find triples that satisfy R1, R2, and R3.
    result = []
    for (a1, a2), count_R1 in counts_R1.items():
        if a2 not in map_R2 or a1 not in map_R3:
            continue
    
        r2_a3_counts = map_R2[a2]
        r3_a3_counts = map_R3[a1]
    
        candidate_a3_counts = r2_a3_counts
        other_a3_counts = r3_a3_counts
        
        if len(candidate_a3_counts) > len(other_a3_counts):
            candidate_a3_counts, other_a3_counts = other_a3_counts, candidate_a3_counts
        
        for a3, candidate_count in candidate_a3_counts.items():
            if a3 in other_a3_counts:
                copies = count_R1 * candidate_count * other_a3_counts[a3]
                for _ in range(copies):
                    result.append((a1, a2, a3))

    # Extend the triples through R4, R5, ..., R10.
    for right in tail:
        result = join_hash(result, right)

    return result

query = list(full_query)
iterations = 10

start = datetime.datetime.now()
for _ in range(iterations):
    rows = fractional_hypertree_join(query)
elapsed = (datetime.datetime.now() - start).total_seconds() / iterations

print(f"{len(rows)} rows, {elapsed} seconds per run")