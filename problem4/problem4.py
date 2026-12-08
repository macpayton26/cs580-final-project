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
    n = len(query)

    for i in range(0, n-2):
        query[i] = semijoin_forward(query[i], query[i+1])
    for i in range(n-1, -1, -1):
        query[i] = semijoin_backward(query[i-1], query[i])

    result = query[0]
    for i in range(1, n - 1):
        result = join_hash(result, query[i])

def line_join_naive(query):
    n = len(query)

    result = query[0]
    for i in range(1, n - 1):
        result = join_hash(result, query[i])

    return result

def driver():
    # code goes here
    # start time
    # line_join_yannakakis()
    # end time
    # y_time_passed = start time - end time
    # star time
    # line_join_naive()
    # end time
    # n_time_passed = start time - end time
    # write results to file