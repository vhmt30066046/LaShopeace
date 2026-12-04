# Graph (danh sách kề, lưu trong Hash Map) — liên kết các danh mục hay mua cùng nhau
from dsa.hash_map import HashMap
from dsa.array import DynArray

class Graph:
    def __init__(s):
        s.m = HashMap(256)
    def edge(s, a, b):
        if a == b:
            return
        s.link(a, b)
        s.link(b, a)
    def link(s, a, b):
        l = s.m.get(a)
        if l is None:
            l = DynArray()
            s.m.put(a, l)
        i = 0
        while i < l.n:
            if l.a[i] == b:
                return
            i += 1
        l.push(b)
    def near(s, a):
        l = s.m.get(a)
        return l.copy_out() if l is not None else []
