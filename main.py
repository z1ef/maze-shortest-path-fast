import os

# Cell codes in the padded grid: 0 open/unvisited, 3 wall,
# 4/5 side-A parity marks, 6/7 side-B parity marks, 8 probe marks.
_CELL_TBL = bytes(0 if c in (46, 83, 69) else 3 for c in range(256))
_BIT_TBL = bytes(49 if c in (46, 83, 69) else 48 for c in range(256))


def build_grid(flat, C, R, sr, sc, er, ec):
    W = C + 2
    grid = bytearray(b"\x03" * ((R + 2) * W))
    joined = flat.translate(_CELL_TBL)
    pos = W + 1
    for r in range(R):
        grid[pos:pos + C] = joined[r * C:(r + 1) * C]
        pos += W
    s = (sr + 1) * W + sc + 1
    e = (er + 1) * W + ec + 1
    grid[s] = 4
    grid[e] = 6
    return grid, W, s, e


def cell_from_grid(grid, W, s, e, visited=()):
    # Bidirectional BFS, expansions inlined. Parity marks encode the
    # level parity, so no distance array is stored: meeting the other
    # side's current-frontier mark gives da+db+1 at level end, meeting
    # its other mark gives da+db at once (both exact). Queues are
    # lists drained by head index; the smaller frontier expands next.
    for n in visited:
        grid[n] = 0
    grid[s] = 4
    grid[e] = 6
    qa = [s]
    qb = [e]
    ha = hb = 0
    lea = leb = 1
    cda = cdb = 0
    g = grid
    while True:
        if ha == lea or hb == leb:
            return -1
        if lea - ha <= leb - hb:
            am = 4 if cda & 1 else 5
            bcur = 6 + (cdb & 1)
            found = False
            ap = qa.append
            while ha < lea:
                u = qa[ha]
                ha += 1
                n = u - W
                v = g[n]
                if v == 0:
                    g[n] = am
                    ap(n)
                elif v > 5:
                    if v == bcur:
                        found = True
                    else:
                        return cda + cdb
                n = u + W
                v = g[n]
                if v == 0:
                    g[n] = am
                    ap(n)
                elif v > 5:
                    if v == bcur:
                        found = True
                    else:
                        return cda + cdb
                n = u - 1
                v = g[n]
                if v == 0:
                    g[n] = am
                    ap(n)
                elif v > 5:
                    if v == bcur:
                        found = True
                    else:
                        return cda + cdb
                n = u + 1
                v = g[n]
                if v == 0:
                    g[n] = am
                    ap(n)
                elif v > 5:
                    if v == bcur:
                        found = True
                    else:
                        return cda + cdb
            if found:
                return cda + cdb + 1
            lea = len(qa)
            cda += 1
        else:
            bm = 6 if cdb & 1 else 7
            acur = 4 + (cda & 1)
            found = False
            ap = qb.append
            while hb < leb:
                u = qb[hb]
                hb += 1
                n = u - W
                v = g[n]
                if v == 0:
                    g[n] = bm
                    ap(n)
                elif v == 4 or v == 5:
                    if v == acur:
                        found = True
                    else:
                        return cda + cdb
                n = u + W
                v = g[n]
                if v == 0:
                    g[n] = bm
                    ap(n)
                elif v == 4 or v == 5:
                    if v == acur:
                        found = True
                    else:
                        return cda + cdb
                n = u - 1
                v = g[n]
                if v == 0:
                    g[n] = bm
                    ap(n)
                elif v == 4 or v == 5:
                    if v == acur:
                        found = True
                    else:
                        return cda + cdb
                n = u + 1
                v = g[n]
                if v == 0:
                    g[n] = bm
                    ap(n)
                elif v == 4 or v == 5:
                    if v == acur:
                        found = True
                    else:
                        return cda + cdb
            if found:
                return cda + cdb + 1
            leb = len(qb)
            cdb += 1


def uni_from_grid(grid, W, s, e, visited=()):
    for n in visited:
        grid[n] = 0
    grid[s] = 4
    grid[e] = 0
    q = [s]
    ap = q.append
    g = grid
    head = 0
    d = 0
    level_end = 1
    while head < len(q):
        if head == level_end:
            d += 1
            level_end = len(q)
        u = q[head]
        head += 1
        n = u - W
        if g[n] == 0:
            if n == e:
                return d + 1
            g[n] = 4
            ap(n)
        n = u + W
        if g[n] == 0:
            if n == e:
                return d + 1
            g[n] = 4
            ap(n)
        n = u - 1
        if g[n] == 0:
            if n == e:
                return d + 1
            g[n] = 4
            ap(n)
        n = u + 1
        if g[n] == 0:
            if n == e:
                return d + 1
            g[n] = 4
            ap(n)
    return -1


def probe(grid, W, s, e, er, ec, cap):
    stack = [(s, 0)]
    grid[s] = 8
    visited = [s]
    exp = 0
    max_depth = 0
    while stack:
        u, d = stack.pop()
        exp += 1
        if d > max_depth:
            max_depth = d
        if exp > cap:
            return None, visited, False, max_depth
        if u == e:
            return d, visited, True, max_depth
        r, c = divmod(u, W)
        cand = []
        n = u - W
        v = grid[n]
        if v != 3 and v != 8:
            cand.append((abs(r - 1 - er) + abs(c - ec), n))
        n = u + W
        v = grid[n]
        if v != 3 and v != 8:
            cand.append((abs(r + 1 - er) + abs(c - ec), n))
        n = u - 1
        v = grid[n]
        if v != 3 and v != 8:
            cand.append((abs(r - er) + abs(c - 1 - ec), n))
        n = u + 1
        v = grid[n]
        if v != 3 and v != 8:
            cand.append((abs(r - er) + abs(c + 1 - ec), n))
        cand.sort(reverse=True)
        nd = d + 1
        for _, n in cand:
            if grid[n] != 8:
                grid[n] = 8
                visited.append(n)
                stack.append((n, nd))
    return None, visited, True, max_depth


def build_mask(flat, C, R):
    W = C + 1
    mask = 0
    shift = 0
    for r in range(R):
        row = flat[r * C:(r + 1) * C]
        mask |= int(row.translate(_BIT_TBL)[::-1], 2) << shift
        shift += W
    return mask


def column_barrier(open_mask, C, sc, ec):
    if sc == ec:
        return False
    W = C + 1
    x = open_mask
    sh = W << 11
    while sh >= W:
        x |= x >> sh
        sh >>= 1
    lo, hi = (sc, ec) if sc < ec else (ec, sc)
    if hi - lo <= 1:
        return False
    m = ((1 << (hi - lo - 1)) - 1) << (lo + 1)
    return x & m != m


def solve_bitset(open_mask, C, s_pos, e_pos, budget):
    W = C + 1
    fa = 1 << s_pos
    fb = 1 << e_pos
    va = fa
    vb = fb
    resta = open_mask ^ va
    restb = open_mask ^ vb
    da = db = 0
    while True:
        na = ((fa << 1) | (fa >> 1) | (fa << W) | (fa >> W)) & resta
        da += 1
        if na & vb:
            return da + db
        if not na:
            return -1
        resta ^= na
        va |= na
        fa = na
        nb = ((fb << 1) | (fb >> 1) | (fb << W) | (fb >> W)) & restb
        db += 1
        if nb & va:
            return da + db
        if not nb:
            return -1
        restb ^= nb
        vb |= nb
        fb = nb
        if da + db > budget:
            return None


def l_path_open(flat, C, sr, sc, er, ec):
    # A monotone L route (row-first or column-first) proves the
    # Manhattan distance optimal. Cost O(manhattan) byte checks.
    step_r = 1 if er > sr else -1
    r = sr
    ok = True
    while r != er:
        r += step_r
        if flat[r * C + sc] == 35:
            ok = False
            break
    if ok:
        step_c = 1 if ec > sc else -1
        c = sc
        while c != ec:
            c += step_c
            if flat[er * C + c] == 35:
                ok = False
                break
    if ok:
        return True
    step_c = 1 if ec > sc else -1
    c = sc
    ok = True
    while c != ec:
        c += step_c
        if flat[sr * C + c] == 35:
            ok = False
            break
    if ok:
        r = sr
        while r != er:
            r += step_r
            if flat[r * C + ec] == 35:
                return False
        return True
    return False


def enclosed(flat, C, R, r, c):
    if r > 0 and flat[(r - 1) * C + c] != 35:
        return False
    if r + 1 < R and flat[(r + 1) * C + c] != 35:
        return False
    if c > 0 and flat[r * C + c - 1] != 35:
        return False
    if c + 1 < C and flat[r * C + c + 1] != 35:
        return False
    return True


def solve_maze(data, start, end):
    # Maze occupies data[start:end]; rows end with LF, no trailing LF
    # is guaranteed only at file end, so derive C from the first LF.
    nl = data.find(10, start, end)
    C = (nl - start) if nl >= 0 else (end - start)
    R = (end - start + 1) // (C + 1) if C else 0
    s_off = data.find(83, start, end)
    e_off = data.find(69, start, end)
    sr, sc = divmod(s_off - start, C + 1)
    er, ec = divmod(e_off - start, C + 1)
    manhattan = abs(sr - er) + abs(sc - ec)
    if manhattan == 1:
        return 1
    walls = data.count(35, start, end)
    if walls == 0:
        return manhattan
    flat = data[start:end].replace(b"\n", b"")
    if R == 1 or C == 1:
        # A single row or column: the only route is the segment
        # between S and E; any wall on it blocks the path.
        a = sr * C + sc
        b = er * C + ec
        if a > b:
            a, b = b, a
        return manhattan if flat.find(35, a, b) < 0 else -1
    if enclosed(flat, C, R, sr, sc) or enclosed(flat, C, R, er, ec):
        return -1
    cells = R * C
    if cells < 3000:
        grid, W, s, e = build_grid(flat, C, R, sr, sc, er, ec)
        return cell_from_grid(grid, W, s, e)
    if l_path_open(flat, C, sr, sc, er, ec):
        return manhattan
    if sr != er:
        lo, hi = (sr, er) if sr < er else (er, sr)
        for r in range(lo + 1, hi):
            if flat[r * C:(r + 1) * C].count(35) == C:
                return -1
    open_mask = build_mask(flat, C, R)
    if column_barrier(open_mask, C, sc, ec):
        return -1
    open_cells = cells - walls
    if walls * 200 >= cells * 97:
        grid, GW, s, e = build_grid(flat, C, R, sr, sc, er, ec)
        return uni_from_grid(grid, GW, s, e)
    grid, W, s, e = build_grid(flat, C, R, sr, sc, er, ec)
    cap = cells // 14
    if cap < 3000:
        cap = 3000
    elif cap > 7000:
        cap = 7000
    path_len, visited, exhausted, max_depth = probe(
        grid, W, s, e, er + 1, ec + 1, cap)
    if path_len is not None:
        if path_len == manhattan:
            return manhattan
        est_l = path_len // 3
        if est_l < manhattan:
            est_l = manhattan
        if est_l * cells >= open_cells * 2200:
            return cell_from_grid(grid, W, s, e, visited)
        budget = manhattan + open_cells * 1200 // cells + 200
        if budget > path_len:
            budget = path_len
    elif exhausted:
        return -1
    elif max_depth * 10 >= cap * 9:
        return uni_from_grid(grid, W, s, e, visited)
    elif walls * 20 >= cells * 9:
        return cell_from_grid(grid, W, s, e, visited)
    else:
        budget = manhattan + open_cells * 1200 // cells
    ans = solve_bitset(open_mask, C, sr * (C + 1) + sc,
                       er * (C + 1) + ec, budget)
    if ans is None:
        ans = cell_from_grid(grid, W, s, e, visited)
    return ans


def solve_file(data):
    if not data:
        return b""
    answers = []
    start = 0
    n = len(data)
    while start < n:
        sep = data.find(b"\n\n", start)
        end = sep if sep >= 0 else n
        if end > start:
            answers.append(str(solve_maze(data, start, end)))
        if sep < 0:
            break
        start = sep + 2
    if not answers:
        return b""
    return ("\n".join(answers) + "\n").encode()


def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    for name in os.listdir(ind):
        if not name.endswith(".in"):
            continue
        fd = os.open(os.path.join(ind, name), os.O_RDONLY)
        parts = []
        while True:
            chunk = os.read(fd, 1 << 20)
            if not chunk:
                break
            parts.append(chunk)
        os.close(fd)
        data = parts[0] if len(parts) == 1 else b"".join(parts)
        out = solve_file(data)
        ofd = os.open(os.path.join(outd, name[:-3] + ".out"),
                      os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
        view = memoryview(out)
        while view:
            written = os.write(ofd, view)
            view = view[written:]
        os.close(ofd)
    os._exit(0)


main()
