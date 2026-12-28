from shutters import *
def run():
    for block in [crawler,lambda:column(-1),lambda:column(1)]:finish(block())