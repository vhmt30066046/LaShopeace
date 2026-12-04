# Merge Sort và Binary Search tự viết

def _before(x, y, desc):
    if desc:
        return x > y
    return x < y

def merge_sort(a, n, key, desc=False):
    t = [None] * n
    _ms(a, t, 0, n - 1, key, desc)

def _ms(a, t, lo, hi, key, desc):
    if lo >= hi:
        return
    m = (lo + hi) // 2
    _ms(a, t, lo, m, key, desc)
    _ms(a, t, m + 1, hi, key, desc)
    i = lo
    j = m + 1
    k = lo
    while i <= m and j <= hi:
        if _before(key(a[j]), key(a[i]), desc):
            t[k] = a[j]
            j += 1
        else:
            t[k] = a[i]
            i += 1
        k += 1
    while i <= m:
        t[k] = a[i]
        i += 1
        k += 1
    while j <= hi:
        t[k] = a[j]
        j += 1
        k += 1
    k = lo
    while k <= hi:
        a[k] = t[k]
        k += 1

def lower_bound(a, n, key, v):
    """Vị trí đầu tiên có key >= v (mảng đã sắp xếp tăng dần)."""
    lo = 0
    hi = n
    while lo < hi:
        m = (lo + hi) // 2
        if key(a[m]) < v:
            lo = m + 1
        else:
            hi = m
    return lo

def upper_bound(a, n, key, v):
    """Vị trí đầu tiên có key > v (mảng đã sắp xếp tăng dần)."""
    lo = 0
    hi = n
    while lo < hi:
        m = (lo + hi) // 2
        if key(a[m]) <= v:
            lo = m + 1
        else:
            hi = m
    return lo
