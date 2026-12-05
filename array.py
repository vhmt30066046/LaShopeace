# Automatic table generation: automatic size adjustment, without using list.append
class DynArray:
    def __init__(s):
        s.a = [None] * 8
        s.cap = 8
        s.n = 0
    def push(s, v):
        if s.n == s.cap:
            b = [None] * (s.cap * 2)
            i = 0
            while i < s.n:
                b[i] = s.a[i]
                i += 1
            s.a = b
            s.cap = s.cap * 2
        s.a[s.n] = v
        s.n += 1
    def copy_out(s):
        r = [None] * s.n
        i = 0
        while i < s.n:
            r[i] = s.a[i]
            i += 1
        return r
