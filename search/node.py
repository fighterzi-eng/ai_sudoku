
 
 
class Node:
    ALL_VALUES = tuple(range(1, 10))
 
    def __init__(self, x, y, value=0):
        self.x = x                
        self.y = y                
        self.constraints = []     
        self.domain = []
        self.reset(value)
 
   
    def reset(self, value=0):
        
        self.domain = [value] if value else list(self.ALL_VALUES)
 
    def remove(self, value):
      
        if value in self.domain:
            self.domain.remove(value)
            return True
        return False
 
    def assign(self, value):
        self.domain = [value]
 
    def snapshot(self):
        return self.domain[:]#shallow copy
    
 
    def restore(self, saved):
        self.domain = saved[:]
 
   
    def is_assigned(self):
        return len(self.domain) == 1
 
    def is_empty(self):
       
        return len(self.domain) == 0
 
    @property
    def value(self):
       
        return self.domain[0] if self.is_assigned() else 0
 
    
    def get_children(self):
     
        return [c.b for c in self.constraints]
 
    def __repr__(self):
        return f"Node({self.x},{self.y},{self.domain})"
 