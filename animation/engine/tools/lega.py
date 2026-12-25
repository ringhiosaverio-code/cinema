"""lega.py scena.py [--scrivi] : trova le lambda che usano l'istante `t` senza legarlo (t=t): lette piu tardi, vedrebbero un altro istante"""
import ast, sys
def cerca(src):
    L = src.split('\n'); T = ast.parse(src); out = []
    for F in [n for n in ast.walk(T) if isinstance(n, ast.FunctionDef)]:
        ass = [n.lineno * 10000 + n.col_offset for n in ast.walk(F) if isinstance(n, ast.Name) and n.id == 't' and isinstance(n.ctx, ast.Store)]
        if len(ass) < 2: continue # one instant only: nothing can go wrong
        for n in ast.walk(F):
            if not isinstance(n, ast.Lambda) or any(a.arg == 't' for a in n.args.args): continue
            if n.lineno * 10000 + n.col_offset < min(ass): continue
            def usa(m): # a free t in the body
                if isinstance(m, ast.Lambda) and any(a.arg == 't' for a in m.args.args): return any(usa(d) for d in m.args.defaults)
                if isinstance(m, ast.Name) and m.id == 't': return True
                return any(usa(c) for c in ast.iter_child_nodes(m))
            if usa(n.body): out.append((n.lineno, n.col_offset, n.body.lineno, n.body.col_offset))
    return sorted(set(out), reverse=True)
if __name__ == '__main__':
    p = sys.argv[1]; s = open(p).read(); L = [l.encode() for l in s.split('\n')]; R = cerca(s)
    for a, b, c, d in R:
        assert a == c; k = L[a - 1].rfind(b':', b, d); print(a, L[a - 1][b:b + 70].decode(errors='ignore'))
        if '--scrivi' in sys.argv: L[a - 1] = L[a - 1][:k] + b', t=t' + L[a - 1][k:]
    if '--scrivi' in sys.argv: open(p, 'w').write('\n'.join(l.decode() for l in L))
    print(len(R), 'lambda', 'legate' if '--scrivi' in sys.argv else 'da legare')
