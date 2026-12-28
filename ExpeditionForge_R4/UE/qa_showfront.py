"""Collect every frame through the opening, and continue the ordinary dual-route tests."""
from qa_front import *
import qa_front
class Case(qa_front.Case):
    def enter(self):
        super().enter()
        if GPU:self.stills=set(range(0,round(23.*HZ)))
