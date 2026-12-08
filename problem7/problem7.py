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

def triangle_bag(R1, R2, R3, R4):
    # q[{A1, A2, A3}] = R1 join R2 join R3 join pi_A3(R4)
    R3_set = set(R3)
    A3_R4 = {a3 for (a3, a4) in R4}
    bag = []
    for (a1, a2, a3) in join_hash(R1, R2):      # at most N^2 tuples
        if (a1, a3) in R3_set and a3 in A3_R4:  # O(1) checks
            bag.append((a1, a2, a3))
    return bag

def ghw_join(query):
    # R = [R1, ..., R10]
    # Phase 1: one relation per bag
    bags = [triangle_bag(query[0], query[1], query[2], query[3])]   # v1 = {A1, A2, A3}
    for i in range(3, 10):                           # v2..v8
        bags.append(query[i])
 
    # Phase 2: Yannakakis on the path v1 - v2 - ... - v8
    n = len(bags)
    for i in range(0, n - 1):
        bags[i + 1] = semijoin_forward(bags[i], bags[i + 1])
    for i in range(n - 1, 0, -1):
        bags[i - 1] = semijoin_backward(bags[i - 1], bags[i])
 
    result = bags[0]
    for i in range(1, n):
        result = join_hash(result, bags[i])
        print(f"" + len(result) + "\n")
 
    return result

def load_R(fileName):
    tuples = []
    with open(fileName) as f:
        for line in f:
            parts = line.split()
            if len(parts) == 2:
                tuples.append((int(parts[0]), int(parts[1])))
    return tuples

def join_hash(R1, R2):
    map = {} # h, the hashmap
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

R1 = load_R("problem7/problem7_triangle_tail/R1.txt")
R2 = load_R("problem7/problem7_triangle_tail/R2.txt")
R3 = load_R("problem7/problem7_triangle_tail/R3.txt")
R4 = load_R("problem7/problem7_triangle_tail/R4.txt")
R5 = load_R("problem7/problem7_triangle_tail/R5.txt")
R6 = load_R("problem7/problem7_triangle_tail/R6.txt")
R7 = load_R("problem7/problem7_triangle_tail/R7.txt")
R8 = load_R("problem7/problem7_triangle_tail/R8.txt")
R9 = load_R("problem7/problem7_triangle_tail/R9.txt")
R10 = load_R("problem7/problem7_triangle_tail/R10.txt")
query = (R1, R2, R3, R4, R5, R6, R7, R8, R9, R10)

import datetime

iterations = 100
start_time_ghw = datetime.datetime.now()
ghw_results = ghw_join(query)
end_time_ghw = datetime.datetime.now()