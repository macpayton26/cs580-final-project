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

R1 = load_R("problem1/problem1_hash_join/R1.txt")
R2 = load_R("problem1/problem1_hash_join/R2.txt")

results = join_hash(R1,R2)
with open("problem1/problem1-results.txt", "w", encoding="utf-8") as f:
    f.write(f"Length of the result: {len(results)} tuples\n\n")
    for result in results:
        string_result = f"({result[0]}, {result[1]}, {result[2]})\n"
        f.write(string_result)
print(f"Length of the result: {len(results)} tuples")

