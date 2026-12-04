# Queue (FIFO) bằng danh sách liên kết — dùng cho xử lý đơn hàng
from dsa.node import Node
from dsa.array import DynArray

class Queue:
    def __init__(s):
        s.head = None
        s.tail = None
    def enqueue(s, v):
        n = Node(None, v, None)
        if s.tail is None:
            s.head = n
            s.tail = n
        else:
            s.tail.nx = n
            s.tail = n
    def dequeue(s):
        if s.head is None:
            return None
        v = s.head.v
        s.head = s.head.nx
        if s.head is None:
            s.tail = None
        return v
    def remove(s, id):
        n = s.head
        p = None
        while n is not None:
            if n.v.id == id:
                if p is None:
                    s.head = n.nx
                else:
                    p.nx = n.nx
                if n.nx is None:
                    s.tail = p
                return n.v
            p = n
            n = n.nx
        return None
    def to_front(s, id):
        v = s.remove(id)
        if v is not None:
            s.head = Node(None, v, s.head)
            if s.tail is None:
                s.tail = s.head
        return v
    def items(s):
        r = DynArray()
        n = s.head
        while n is not None:
            r.push(n.v)
            n = n.nx
        return r
