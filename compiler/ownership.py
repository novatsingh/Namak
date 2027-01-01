"""Optional compile-time restrictions for Namak's mutable array handles."""

MANAGED = frozenset(('array', 'bytebuf', 'farray'))


def check(program):
    def visit(node, active=frozenset()):
        if isinstance(node, (list, tuple)):
            for value in node:
                visit(value, active)
            return
        if not hasattr(node, 'op'):
            return
        op, args = node.op, node.a
        if op == 'let' and args[0].t in MANAGED and args[1].op == 'id':
            node.fail('strict ownership: cannot copy a mutable handle, use a scoped borrow')
        if op == 'call' and args[0] in program:
            handles = [arg for arg in args[1:] if arg.t in MANAGED]
            if len(set(handles)) != len(handles):
                node.fail('strict ownership: duplicate mutable argument')
            if any(h in active for h in handles):
                node.fail('strict ownership: cannot lend an array during iteration')
        if op in ('drop', 'store', 'borrow_mut') and args[0] in active:
            node.fail('strict ownership: array is read-only during iteration')
        if op == 'for' and args[2] is None and args[1].t in MANAGED:
            visit(args[1], active)
            visit(args[3], active | {args[1]})
            return
        visit(args, active)

    for name, (_, _, body) in program.items():
        visit(body)
        # Namak binds helpers before use, so ordinary call cycles are self calls.
        def recursion(value):
            if isinstance(value, (list, tuple)):
                for child in value:
                    recursion(child)
            elif hasattr(value, 'op'):
                if value.op == 'call' and value.a[0] == name:
                    value.fail('strict mode: use a loop instead of recursion')
                recursion(value.a)
        recursion(body)
