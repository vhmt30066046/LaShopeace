import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsa.hash_map import HashMap
from dsa.stack import Stack
from dsa.queue import Queue
from dsa.max_heap import MaxHeap
from dsa.graph import Graph
from dsa.array import DynArray
from dsa.sorting import merge_sort, lower_bound, upper_bound
from dsa.strings import contains

class Item:
    def __init__(s, id): s.id = id

class TestHashMap(unittest.TestCase):
    def test_put_get_overwrite_delete(self):
        m = HashMap(4)                      # tiny size forces collisions
        for i in range(50): m.put("k" + str(i), i)
        for i in range(50): self.assertEqual(m.get("k" + str(i)), i)
        m.put("k7", 700)
        self.assertEqual(m.get("k7"), 700)
        m.delete("k7")
        self.assertFalse(m.has("k7"))
        self.assertIsNone(m.get("k7"))
        self.assertEqual(m.get("missing", "x"), "x")
    def test_empty_key_and_nodes(self):
        m = HashMap(16)
        m.put("", 1)
        self.assertEqual(m.get(""), 1)
        self.assertEqual(m.nodes().n, 1)

class TestStackQueue(unittest.TestCase):
    def test_stack_lifo(self):
        s = Stack(); s.push(1); s.push(2)
        self.assertEqual(s.pop(), 2); self.assertEqual(s.pop(), 1); self.assertIsNone(s.pop())
    def test_queue_fifo_remove_front(self):
        q = Queue()
        for i in (1, 2, 3): q.enqueue(Item(i))
        self.assertEqual(q.dequeue().id, 1)
        q.to_front(3)
        self.assertEqual([x for x in [q.items().a[0].id, q.items().a[1].id]], [3, 2])
        self.assertEqual(q.remove(2).id, 2)
        self.assertIsNone(q.remove(99))
        self.assertEqual(q.dequeue().id, 3)
        self.assertIsNone(q.dequeue())
        q.enqueue(Item(9)); self.assertEqual(q.dequeue().id, 9)

class TestHeapGraph(unittest.TestCase):
    def test_heap_pops_descending(self):
        h = MaxHeap()
        for v in (5, 1, 9, 3, 7, 7, 2): h.push(v, "n" + str(v))
        out = []
        while True:
            t = h.pop()
            if t is None: break
            out.append(t[0])
        self.assertEqual(out, [9, 7, 7, 5, 3, 2, 1])
    def test_graph_symmetric_no_duplicates(self):
        g = Graph(); g.edge("a", "b"); g.edge("a", "b"); g.edge("a", "a")
        self.assertEqual(g.near("a"), ["b"]); self.assertEqual(g.near("b"), ["a"]); self.assertEqual(g.near("z"), [])
    def test_dynarray_grows(self):
        a = DynArray()
        for i in range(100): a.push(i)
        self.assertEqual(a.n, 100); self.assertEqual(a.copy_out()[99], 99)

class TestSorting(unittest.TestCase):
    def test_merge_sort_asc_desc_edge(self):
        a = [5, 2, 8, 2, 1]; merge_sort(a, 5, lambda x: x); self.assertEqual(a, [1, 2, 2, 5, 8])
        merge_sort(a, 5, lambda x: x, True); self.assertEqual(a, [8, 5, 2, 2, 1])
        e = []; merge_sort(e, 0, lambda x: x); self.assertEqual(e, [])
        one = [4]; merge_sort(one, 1, lambda x: x); self.assertEqual(one, [4])
    def test_binary_search_bounds(self):
        a = [1, 2, 2, 2, 5, 9]
        self.assertEqual(lower_bound(a, 6, lambda x: x, 2), 1)
        self.assertEqual(upper_bound(a, 6, lambda x: x, 2), 4)
        self.assertEqual(lower_bound(a, 6, lambda x: x, 0), 0)
        self.assertEqual(upper_bound(a, 6, lambda x: x, 100), 6)
    def test_contains(self):
        self.assertTrue(contains("red phone case", "phone"))
        self.assertTrue(contains("abc", "abc")); self.assertTrue(contains("abc", ""))
        self.assertFalse(contains("abc", "abcd")); self.assertFalse(contains("abc", "x"))

if __name__ == "__main__":
    unittest.main()
