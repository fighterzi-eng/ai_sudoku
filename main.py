
from game.game import Game, DIFFICULTY
from gui.gui import SudokuGUI
 
game = Game()
gui = SudokuGUI("Sudoku CSP Solver", list(DIFFICULTY))
clues = None   # board as it was when the AI started solving; not None => board locked
 
DEBUG=True
def roles():
    #determine if the cell is bad or player or board originally
    conflicts = game.conflict_cells()
 
    def role(r, c):
        if (r, c) in conflicts:
            return "conflict"
        if game.is_given(r, c) or (clues is not None and clues[r][c]):
            return "given"
        return "solved" if clues is not None else "player"
    return [[role(r, c) for c in range(9)] for r in range(9)]
 
 
def editable():

    return [[clues is None and not game.is_given(r, c) for c in range(9)]
            for r in range(9)]
 
 
def show():
    gui.render(game.grid, roles(), editable())
 
 
def new_random():
    
    global clues
    clues = None
    game.new_random(gui.get_difficulty())
    gui.clear_log()
    gui.set_status("Fill the board yourself or press AI solve.")
    show()
 
 
def blank():
   
    global clues
    clues = None
    game.clear()
    gui.clear_log()
    gui.set_status("Type your puzzle, then press AI solve.")
    show()
 
 
def edit(r, c, text):
   
    if clues is not None:
        return
    last = text[-1:]
    game.set_cell(r, c, int(last) if last.isdigit() and last != "0" else 0)
    show()
 
 
def solve():
    global clues
    ok, info = game.validate(DEBUG)   # info = message, or the trace steps in debug mode
    if not ok:
        gui.clear_log()
        if DEBUG:
            gui.set_status("No solution found, replaying the steps for debugging", "red")
            gui.play(info, roles(), editable())
        else:
            gui.set_status(info, "red")
            show()
        return
    if clues is None:
        clues = [row[:] for row in game.grid]
    result = game.solve()
    gui.clear_log()
    gui.set_status(f"Solved in {result.seconds:.4f}s ({len(result.steps)} trace steps)")
    gui.play(result.steps, roles(), editable())
 
 
gui.set_handlers(new_random=new_random, blank=blank, solve=solve, edit=edit)
new_random()
gui.run()
 