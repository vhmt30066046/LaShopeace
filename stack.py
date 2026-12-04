# Stack (LIFO) bằng danh sách liên kết — dùng cho Undo
from dsa.node import Node

class Stack:
    def __init__(s):
        s.top = None
    def push(s, v):
        s.top = Node(None, v, s.top)
    def pop(s):
        if s.top is None:
            return None
        v = s.top.v
        s.top = s.top.nx
        return v
