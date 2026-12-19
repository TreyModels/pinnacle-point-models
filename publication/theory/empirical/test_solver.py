"""Compare monotone closure with an independent exhaustive mastery-state search."""
import heapq
import random
import unittest
from analyze import bottleneck
def exhaustive(target,pool,start):
    best={start:0}
    q=[(0,start)]
    answer=(target&~start).bit_count()
    while q:
        cost,mastered=heapq.heappop(q)
        if cost!=best[mastered]: continue
        answer=min(answer,max(cost,(target&~mastered).bit_count()))
        for option in pool:
            new=mastered|option
            c=max(cost,(option&~mastered).bit_count())
            if c<best.get(new,100):
                best[new]=c
                heapq.heappush(q,(c,new))
    return answer
class TestSolver(unittest.TestCase):
    def test_random_small_graphs(self):
        rng=random.Random(42)
        for _ in range(1000):
            target,start=[rng.randrange(64) for _ in range(2)]
            pool=[rng.randrange(64) for _ in range(8)]
            self.assertEqual(bottleneck(target,pool,start),exhaustive(target,pool,start))
if __name__=="__main__": unittest.main(argv=["test_solver"])
