
  
def not_equal(va, vb):
    return va != vb
 
 
class Constraint:
    def __init__(self, a, b, eval_fn=not_equal):
        self.a = a
        self.b = b
        self.eval = eval_fn   # eval returns true if consistent with the given function True if consistent
 
    def is_consistent(self, va, vb):
        return self.eval(va, vb)
 
    def revise(self):
        #consistency check along the edge needed for ac-3
        removed = [va for va in self.a.domain
                   if not any(self.eval(va, vb) for vb in self.b.domain)]
        for va in removed:
            self.a.remove(va)
        return removed
 