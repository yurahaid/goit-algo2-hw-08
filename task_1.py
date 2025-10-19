import random
import time

from lru_cache import LRUCache

cache_for_sum = LRUCache(capacity=1000)

def range_sum_no_cache(array, left, right):
    result = 0
    for i in range(left, right + 1):
        result += array[i]

    return result

def update_no_cache(array, index, value):
    array[index] = value

    return array

def range_sum_with_cache(array, left, right):
    cache_key = (left, right)
    cached_value = cache_for_sum.get(cache_key)
    if cached_value != -1:
        return cached_value

    value = range_sum_no_cache(array, left, right)
    cache_for_sum.put(cache_key, value)

    return value

def update_with_cache(array, index, value):
    cache_for_sum.delete_by_index(index)

    return update_no_cache(array, index, value)

def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [(random.randint(0, n//2), random.randint(n//2, n-1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:        # ~3% запитів — Update
            idx = random.randint(0, n-1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:                                 # ~97% — Range
            if random.random() < p_hot:       # 95% — «гарячі» діапазони
                left, right = random.choice(hot)
            else:                             # 5% — випадкові діапазони
                left = random.randint(0, n-1)
                right = random.randint(left, n-1)
            queries.append(("Range", left, right))
    return queries

n = 100_000
arr = list(range(0, n))

queries = make_queries(n, 50_000)

start = time.time()
for query in queries:
    if query[0] == "Update":
        update_no_cache(arr, query[1], query[2])
    elif query[0] == "Range":
        range_sum_no_cache(arr, query[1], query[2])

time_without_cache = time.time() - start

start = time.time()
for query in queries:
    if query[0] == "Update":
        update_with_cache(arr, query[1], query[2])
    elif query[0] == "Range":
        range_sum_with_cache(arr, query[1], query[2])

time_with_cache = time.time() - start

print("Без кешу:", time_without_cache)
print("LRU-кеш:", time_with_cache, f"прискорення ×{time_without_cache/time_with_cache:.1f}")