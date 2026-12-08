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

def semijoin_forward(left, right):
    keys = set()
    for i in range(len(left)):
        b = left[i][1]
        keys.add(b)

    result = []
    for j in range(len(right)):
        b = right[j][0]        
        c = right[j][1]
        if b in keys:
            result.append((b, c))

    return result

def semijoin_backward(left, right):
    keys = set()
    for j in range(len(right)):
        keys.add(right[j][0])

    result = []
    for i in range(len(left)):
        a = left[i][0]
        b = left[i][1]
        if b in keys:
            result.append((a, b))

    return result

def line_join_yannakakis(query):
    query = list(query)  # copy so the caller's relations aren't mutated
    n = len(query)

    for i in range(0, n - 1):
        query[i + 1] = semijoin_forward(query[i], query[i + 1])
    for i in range(n - 1, 0, -1):
        query[i - 1] = semijoin_backward(query[i - 1], query[i])

    result = query[0]
    for i in range(1, n):
        result = join_hash(result, query[i])

    return result

def line_join_naive(query):
    n = len(query)

    result = query[0]
    for i in range(1, n):
        result = join_hash(result, query[i])

    return result

def load_R(fileName):
    tuples = []
    with open(fileName) as f:
        for line in f:
            parts = line.split()
            if len(parts) == 2:
                tuples.append((int(parts[0]), int(parts[1])))
    return tuples

R1 = load_R("problem5/problem5_selective_4line/R1.txt")
R2 = load_R("problem5/problem5_selective_4line/R2.txt")
R3 = load_R("problem5/problem5_selective_4line/R3.txt")
R4 = load_R("problem5/problem5_selective_4line/R4.txt")
query = (R1, R2, R3, R4)

import datetime

iterations = 100
start_time_yan = datetime.datetime.now()
for n in range(0, iterations):
    results_yan = line_join_yannakakis(query)
end_time_yan = datetime.datetime.now()
yan_elapsed = (end_time_yan - start_time_yan).total_seconds() / iterations

start_time_naive = datetime.datetime.now()
for n in range(0, iterations):
    results_n = line_join_naive(query)
end_time_naive = datetime.datetime.now()
naive_elapsed = (end_time_naive - start_time_naive).total_seconds() / iterations

print(yan_elapsed)
print(naive_elapsed)
print(results_yan == results_n)

with open("problem5/problem5-results.txt", "a", encoding="utf-8") as f:
    f.write(f"Iterations: {iterations}\n")
    f.write(f"Yannakakis time: {yan_elapsed:.6f} seconds\n")
    f.write(f"Naive time: {naive_elapsed:.6f} seconds\n")
    f.write(f"Results are equal: {results_yan == results_n}\n")
    f.write("-" * 40 + "\n")