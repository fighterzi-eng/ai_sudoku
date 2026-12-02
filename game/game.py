
import random
import time
from dataclasses import dataclass
 
from search.search import Search
 
# number of pre-filled cells 
DIFFICULTY = {"easy": 40, "medium": 32, "hard": 25}
 
 
@dataclass
class SolveResult:
    solved: bool
    grid: list
    steps: list        # trace (Step objects) when record=True, else empty
    seconds: float
 
 
class Game:
    def __init__(self):
        self.puzzle = self.blank_grid()   # givens (locked cells)
        self.grid = self.blank_grid()     # current board ,givens and player entries
 
    @staticmethod
    def blank_grid():
        return [[0] * 9 for _ in range(9)]
 
  
    def clear(self):
       
        self.puzzle = self.blank_grid()
        self.grid = self.blank_grid()
 
    def new_random(self, difficulty="medium"):
  
        full = Search(self.blank_grid())
        full.solve(True)
        solution = full.to_grid()
        keep = set(random.sample(range(81), DIFFICULTY[difficulty]))
        self.puzzle = [[solution[r][c] if r * 9 + c in keep else 0
                        for c in range(9)] for r in range(9)]
        self.grid = [row[:] for row in self.puzzle]
 
    def load(self, grid):
      
        self.puzzle = [row[:] for row in grid]
        self.grid = [row[:] for row in grid]
        return self.validate()
 
 
    def is_given(self, r, c):
        return self.puzzle[r][c] != 0
 
    def set_cell(self, r, c, value):
        
        if not self.is_given(r, c):
            self.grid[r][c] = value
 
    
    def conflict_cells(self):
        # returns the set of every bad move
        search = Search(self.grid)
        return {(r, c) for r in range(9) for c in range(9)
                if self.grid[r][c] and search.find_conflicts(r, c, self.grid[r][c])}
 
    def validate(self,debug=False):
      
        bad = self.conflict_cells()
        if bad:
            cells = ", ".join(f"({r + 1},{c + 1})" for r, c in sorted(bad))
            return False, f"Rule violated at (row,col): {cells}"
        test=Search(self.grid,debug)
        if not test.solve():
            if debug:
                return False,test.steps
            return False, "The board has no solution"
        return True, "OK"
 
    def is_complete(self):
        return all(all(row) for row in self.grid) and not self.conflict_cells()
 
  
    def solve(self, record=True):
     
        search = Search(self.grid, record)
        start = time.perf_counter()
        solved = search.solve()
        seconds = time.perf_counter() - start
        if solved:
            self.grid = search.to_grid()
        return SolveResult(solved, self.grid, search.steps, seconds)
 