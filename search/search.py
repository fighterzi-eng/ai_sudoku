
import random
from collections import deque, namedtuple 
import heapq
from search.constraint import Constraint, not_equal
from search.node import Node
 
# One entry of the solving trace: what happened + the board right after it.
Step = namedtuple("Step", "message grid")
 
 
class Search:
    def __init__(self, grid, record=False):

        self.nodes = [[Node(r, c, grid[r][c]) for c in range(9)] for r in range(9)]
        self.constraints = []   # all arcs
        self.incoming = {}      # node -> arcs pointing INTO it (used by AC-3)
        self.record = record
        self.steps = []
        self._build_constraints()
        self.heap=[]
        # actually useless but no harm in doing it as i am not sure if its implemented in the standar way
        heapq.heapify(self.heap)

 

    def _build_constraints(self):
        seen = set()  # two cells can share a row AND a box: add the arc once
        for group in self._groups():
            for a in group:
                for b in group:
                    if a is not b and (a, b) not in seen:
                        seen.add((a, b))
                        arc = Constraint(a, b, not_equal)
                        a.constraints.append(arc)
                        self.constraints.append(arc)
                        self.incoming.setdefault(b, []).append(arc)
 
    def _groups(self):
       
        n = self.nodes
        rows = [[n[r][c] for c in range(9)] for r in range(9)]
        cols = [[n[r][c] for r in range(9)] for c in range(9)]
        boxes = [[n[br + i][bc + j] for i in range(3) for j in range(3)]
                 for br in (0, 3, 6) for bc in (0, 3, 6)]
        return rows + cols + boxes
 
   
    def ac3(self, arcs=None):
     
        queue = deque(self.constraints if arcs is None else arcs)
        while queue:
            arc = queue.popleft()
            removed = arc.revise()
            if not removed:
                continue
            a, b = arc.a, arc.b
            self._log(f"Revise ({a.x},{a.y})->({b.x},{b.y}): "f"removed {removed}, domain = {a.domain}")
            # empty domain
            if a.is_empty():

                return False
            #adds multiple items at once,arcs related to a need to be checked againg bec a domain has been changed            
            queue.extend(k for k in self.incoming[a] if k.a is not b)
        return True
 
  
    def solve(self,randomize=False):
    
        self._log("Start: domains initialised from the puzzle")
        return self.ac3() and self._backtrack(randomize=randomize)
 
    def _backtrack(self,randomize):
        cell = self._select_unassigned()
        if cell is None:
            return True                      # every cell has one value -> solved
        values = cell.domain[:]
        #applying lcv
        if randomize is False:
            pre=self.record
            self.record=False
            for value in values:
                saved = self._snapshot()
                cell.assign(value)

                if not self.ac3(self.incoming[cell]):
                    self._restore(saved)
                    continue
                av_vals=self.available_choices()
                heapq.heappush(self.heap,(av_vals,value))
                self._restore(saved)
        
            self.record=pre

            values=[]
            for it in range(len(self.heap)):
                _,value=heapq.heappop(self.heap)
                values.append(value)
            values.reverse()
            self.heap=[]

        else:
            random.shuffle(values)




     
        for value in values:
            
            saved = self._snapshot()
            cell.assign(value)
            self._log(f"Guess ({cell.x},{cell.y}) = {value}")
            if self.ac3(self.incoming[cell]) and self._backtrack(randomize=randomize):
                return True
            self._restore(saved)
            self._log(f"Backtrack: ({cell.x},{cell.y}) != {value}")
        return False
 
    def _select_unassigned(self):
        #uses mrv
        free = [n for row in self.nodes for n in row if not n.is_assigned()]
        return min(free, key=lambda n: len(n.domain)) if free else None
 
    def _snapshot(self):
        return [[n.snapshot() for n in row] for row in self.nodes]
 
    def _restore(self, saved):
        for row, saved_row in zip(self.nodes, saved):
            for node, domain in zip(row, saved_row):
                node.restore(domain)
 
    def find_conflicts(self, r, c, value):
       
        return [n for n in self.nodes[r][c].get_children() if n.value == value]
 
    def to_grid(self):
        return [[n.value for n in row] for row in self.nodes]
 
    def _log(self, message):
        if self.record:
            self.steps.append(Step(message, self.to_grid()))



    def available_choices(self):
        return sum(len(n.domain) for row in self.nodes for n in row)