"""Field menu helpers for journeys: use_tool(j, row) and set_magic(j, row); rows from 0."""
def tap(j, k): j.do(k, 6); j.do('', 34)
def use_tool(j, row):
    tap(j, 'start'); tap(j, 'down'); tap(j, 'a')
    for _ in range(row): tap(j, 'down')
    tap(j, 'a')
def set_magic(j, row):
    tap(j, 'start'); tap(j, 'down'); tap(j, 'down'); tap(j, 'a')
    for _ in range(row): tap(j, 'down')
    tap(j, 'a'); tap(j, 'b'); tap(j, 'b')
