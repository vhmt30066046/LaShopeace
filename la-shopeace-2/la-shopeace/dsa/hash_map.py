# Hash Map tự viết: băm djb2, xử lý đụng độ bằng danh sách liên kết (chaining)
from dsa.node import Node
from dsa.array import DynArray

class HashMap:
    def __init__(s, size=1024):
        s.b = [None] * size
        s.size = size
    def h(s, k):
        x = 5381 % s.size
        for c in str(k).encode():
            x = (x * 33 + c) % s.size
        return x
    def put(s, k, v):
        i = s.h(k)
        n = s.b[i]
        while n is not None:
            if n.k == k:
                n.v = v
                return
            n = n.nx
        s.b[i] = Node(k, v, s.b[i])
    def get(s, k, d=None):
        n = s.b[s.h(k)]
        while n is not None:
            if n.k == k:
                return n.v
            n = n.nx
        return d
    def has(s, k):
        n = s.b[s.h(k)]
        while n is not None:
            if n.k == k:
                return True
            n = n.nx
        return False
    def delete(s, k):
        i = s.h(k)
        n = s.b[i]
        p = None
        while n is not None:
            if n.k == k:
                if p is None:
                    s.b[i] = n.nx
                else:
                    p.nx = n.nx
                return
            p = n
            n = n.nx
    def nodes(s):
        r = DynArray()
        i = 0
        while i < s.size:
            n = s.b[i]
            while n is not None:
                r.push(n)
                n = n.nx
            i += 1
        return r
