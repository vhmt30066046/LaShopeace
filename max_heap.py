# Max Heap (mảng nhị phân) — dùng cho Best seller và gợi ý
from dsa.array import DynArray

class MaxHeap:
    def __init__(s):
        s.a = DynArray()
    def push(s, score, item):
        s.a.push(None)
        i = s.a.n - 1
        A = s.a.a
        while i > 0 and A[(i - 1) // 2][0] < score:
            A[i] = A[(i - 1) // 2]
            i = (i - 1) // 2
        A[i] = (score, item)
    def pop(s):
        if s.a.n == 0:
            return None
        A = s.a.a
        top = A[0]
        last = A[s.a.n - 1]
        s.a.n -= 1
        n = s.a.n
        if n > 0:
            i = 0
            while True:
                c = i * 2 + 1
                if c >= n:
                    break
                if c + 1 < n and A[c + 1][0] > A[c][0]:
                    c += 1
                if A[c][0] <= last[0]:
                    break
                A[i] = A[c]
                i = c
            A[i] = last
        return top
