"""Boîte à outils des modèles. Repère du jeu : y vers le haut, avant = +z, mètres.
Blender (module bpy) sert de noyau géométrique : simplification, lissage, biseaux, booléens, occlusion par lancer de rayons."""
import os, json, struct, gzip, math
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from skimage.measure import marching_cubes

SORTIE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'modeles')
os.makedirs(SORTIE, exist_ok=True)
rng = np.random.default_rng(12)

def lin(h):
    """couleur '#rrggbb' vers linéaire"""
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def lisse(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def norm(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
ID = np.eye(3)

def _g(ix, iy, iz):
    h = (ix * 374761393 + iy * 668265263 + iz * 2147483647) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffff) / 65535
def bruit3(p):
    p = np.asarray(p, float); i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1): r = r + _g(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz) * (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
    return r
def fbm3(p, o=3): return sum(bruit3(np.asarray(p) * 2 ** k + 17 * k) * .5 ** k for k in range(o)) / sum(.5 ** k for k in range(o))

class Maille:
    """accumulateur de triangles, un seul matériau par maille (voir Modele pour en réunir plusieurs)"""
    def __init__(s): s.p, s.n, s.c, s.u, s.f, s.k, s.j, s.w = [], [], [], [], [], 0, [], []
    def ajouter(s, p, f, n=None, c=(1, 1, 1), ao=1., u=None, j=None, w=None):
        p = np.asarray(p, float).reshape(-1, 3); f = np.asarray(f, int).reshape(-1, 3)
        if n is None: n = normales(p, f)
        c = np.broadcast_to(np.asarray(c, float), (len(p), 3)); ao = np.broadcast_to(np.asarray(ao, float).reshape(-1), (len(p),)) if np.ndim(ao) else np.full(len(p), ao)
        s.p.append(p); s.n.append(np.broadcast_to(n, p.shape)); s.c.append(np.c_[c, ao]); s.u.append(np.full((len(p), 2), -1.) if u is None else np.asarray(u, float).reshape(-1, 2)); s.f.append(f + s.k); s.k += len(p)
        s.j.append(np.zeros((len(p), 4), int) if j is None else np.asarray(j, int)); s.w.append(np.tile([1., 0, 0, 0], (len(p), 1)) if w is None else np.asarray(w, float)); return s
    def tab(s):
        if not s.p: return dict(p=np.zeros((0, 3)), n=np.zeros((0, 3)), c=np.zeros((0, 4)), u=np.zeros((0, 2)), f=np.zeros((0, 3), int), j=np.zeros((0, 4), int), w=np.zeros((0, 4)))
        return dict(p=np.vstack(s.p), n=np.vstack(s.n), c=np.vstack(s.c), u=np.vstack(s.u), f=np.vstack(s.f), j=np.vstack(s.j), w=np.vstack(s.w))
    def fusion(s, o, R=ID, t=(0, 0, 0), e=1., teinte=None, os=None):
        d = o.tab() if isinstance(o, Maille) else o
        if len(d['p']) == 0: return s
        c = d['c'].copy()
        if teinte is not None: c[:, :3] *= teinte
        j = d['j'] if os is None else np.full_like(d['j'], 0) + np.array([os, 0, 0, 0]); w = d['w'] if os is None else np.tile([1., 0, 0, 0], (len(d['p']), 1))
        s.p.append(d['p'] * e @ np.asarray(R).T + t); s.n.append(norm((d['n'] / np.asarray(e)) @ np.asarray(R).T)); s.c.append(c); s.u.append(d['u']); s.f.append(d['f'] + s.k); s.j.append(j); s.w.append(w); s.k += len(d['p']); return s
    def nb(s): return sum(len(f) for f in s.f)

def normales(p, f):
    n = np.zeros_like(p); a = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    for k in range(3): np.add.at(n, f[:, k], a)
    return norm(n)
def facettes(p, f):
    """sépare les faces pour un aspect taillé"""
    q = p[f.ravel()]; g = np.arange(len(q)).reshape(-1, 3); a = norm(np.cross(q[1::3] - q[0::3], q[2::3] - q[0::3])); return q, g, np.repeat(a, 3, 0)

# ------------------------------------------------------------------ formes simples
def boite(M, t, c=(0, 0, 0), R=ID, col=(1, 1, 1), b=None, ao=1., fuseau=(1, 1), os=None, use=.45):
    """pavé à arêtes adoucies ; t = dimensions, fuseau = rétrécissement du haut en x et z"""
    h = np.asarray(t, float) / 2; b = min(.012, h.min() * .4) if b is None else min(b, h.min() * .6); P, NN, F = [], [], []; idx = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                s = np.array([sx, sy, sz])
                for ax in range(3): q = s * (h - b); q[ax] = s[ax] * h[ax]; idx[(sx, sy, sz, ax)] = len(P); n = np.zeros(3); n[ax] = s[ax]; P.append(q); NN.append(n)
    def quad(a, b_, c_, d, n):
        A, B, C_ = P[a], P[b_], P[c_]
        F.extend([(a, b_, c_), (a, c_, d)] if np.dot(np.cross(B - A, C_ - A), n) > 0 else [(a, c_, b_), (a, d, c_)])
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        for s in (-1, 1):
            def key(a, b_): k = [0, 0, 0]; k[ax] = s; k[u] = a; k[v] = b_; return idx[(*k, ax)]
            n = np.zeros(3); n[ax] = s; quad(key(-1, -1), key(1, -1), key(1, 1), key(-1, 1), n)
    nf = len(F)
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        for su in (-1, 1):   # arêtes parallèles à ax
            for sv in (-1, 1):
                def ke(a, face): k = [0, 0, 0]; k[ax] = a; k[u] = su; k[v] = sv; return idx[(*k, face)]
                n = np.zeros(3); n[u] = su; n[v] = sv; quad(ke(-1, u), ke(1, u), ke(1, v), ke(-1, v), n)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                a, b_, c_ = (idx[(sx, sy, sz, k)] for k in range(3)); F.append((a, b_, c_) if np.dot(np.cross(P[b_] - P[a], P[c_] - P[a]), (sx, sy, sz)) > 0 else (a, c_, b_))
    F = np.array(F); F[nf:] += 24; P = np.array(P); P = np.vstack([P, P]); NN = NN + NN; k = (P[:, 1] / (2 * h[1]) + .5)[:, None]; P[:, [0, 2]] *= 1 + (np.array(fuseau) - 1) * k
    col = np.asarray(col, float); col = np.vstack([np.tile(col, (24, 1)), np.tile(np.minimum(col * (1 + use) + use * .05, 1), (24, 1))])
    a_ = ao if np.ndim(ao) == 0 else np.interp(k[:, 0], [0, 1], ao); R = np.asarray(R); ax = int(np.argmax(h)); fil = np.c_[P.sum(1) - P[:, ax] + rng.random() * 9, P[:, ax] + rng.random() * 9]; M.ajouter(P @ R.T + c, F, np.array(NN) @ R.T, col, a_, u=fil, j=None if os is None else np.tile([os, 0, 0, 0], (48, 1))); return M

def tube(M, ch, r, col, n=8, ao=1., bout=(True, True), aplat=None, bruit=0., os=None, uv=None, vrille=0.):
    """tube lisse le long d'un chemin ; r et col peuvent varier le long"""
    ch = np.asarray(ch, float); m = len(ch); r = np.broadcast_to(r, (m,)).astype(float); T = norm(np.gradient(ch, axis=0)); u = np.cross(T[0], [0, 1, 0] if abs(T[0][1]) < .9 else [1, 0, 0]); u = norm(u); P, Q, C, A = [], [], [], []
    col = np.asarray(col, float); col = np.broadcast_to(col, (m, 3)) if col.ndim == 1 else col; ao = np.broadcast_to(ao, (m,))
    for i in range(m):
        u = norm(u - T[i] * np.dot(u, T[i])); v = np.cross(T[i], u); a = np.arange(n) / n * 2 * np.pi + vrille * i; d = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v; rr = r[i] * (1 + bruit * (bruit3(ch[i] * 3 + d * 1.3) - .5) * 2) if bruit else r[i]
        P.append(ch[i] + d * np.reshape(rr, (-1, 1)) if bruit else ch[i] + d * r[i]); Q.append(d); C.append(np.tile(col[i], (n, 1))); A.append(np.full(n, ao[i]))
    F = [];
    for i in range(m - 1):
        for k in range(n): a, b = i * n + k, i * n + (k + 1) % n; F += [(a, b, a + n), (b, b + n, a + n)]
    P, Q, C, A = map(np.concatenate, (P, Q, C, A)); k = len(P); extra = []
    for e, i in ((0, 0), (1, m - 1)):
        if bout[e]: P = np.vstack([P, ch[i] + T[i] * r[i] * (.25 if e else -.25)]); Q = np.vstack([Q, T[i] * (1 if e else -1)]); C = np.vstack([C, col[i]]); A = np.r_[A, ao[i]]; q = len(P) - 1; F += [((q, i * n + (j + 1) % n, i * n + j) if not e else (q, i * n + j, i * n + (j + 1) % n)) for j in range(n)]
    F = np.array(F);
    if len(F) and np.dot(np.cross(P[F[0][1]] - P[F[0][0]], P[F[0][2]] - P[F[0][0]]), Q[F[0][0]]) < 0: F = F[:, ::-1]
    M.ajouter(P, F, Q, C, A, j=None if os is None else np.tile([os, 0, 0, 0], (len(P), 1))); return M

def tour(M, prof, col, n=20, c=(0, 0, 0), R=ID, ao=1., os=None, plat=False):
    """solide de révolution autour de y ; prof = [(rayon, y), …] de bas en haut"""
    prof = np.asarray(prof, float); m = len(prof); a = np.arange(n) / n * 2 * np.pi; col = np.asarray(col, float); col = np.broadcast_to(col, (m, 3)) if col.ndim == 1 else col; ao = np.broadcast_to(ao, (m,))
    P = np.stack([prof[:, None, 0] * np.cos(a), np.broadcast_to(prof[:, None, 1], (m, n)), prof[:, None, 0] * np.sin(a)], -1).reshape(-1, 3); F = []
    for i in range(m - 1):
        for k in range(n): p, q = i * n + k, i * n + (k + 1) % n; F += [(p, p + n, q), (q, p + n, q + n)]
    F = np.array(F); C = np.repeat(col, n, 0); A = np.repeat(ao, n)
    if plat: P2, F2, N2 = facettes(P, F); M.ajouter(P2 @ np.asarray(R).T + c, F2, N2 @ np.asarray(R).T, C[F.ravel()], A[F.ravel()], j=None if os is None else np.tile([os, 0, 0, 0], (len(P2), 1))); return M
    d = np.gradient(prof, axis=0); N_ = np.stack([d[:, None, 1] * np.cos(a), np.broadcast_to(-d[:, None, 0], (m, n)), d[:, None, 1] * np.sin(a)], -1).reshape(-1, 3); M.ajouter(P @ np.asarray(R).T + c, F, norm(N_ + 1e-9) @ np.asarray(R).T, C, A, j=None if os is None else np.tile([os, 0, 0, 0], (len(P), 1))); return M

def boule(M, r, c=(0, 0, 0), col=(1, 1, 1), n=12, m=8, ao=1., R=ID, bosse=0., f=2., os=None):
    r = np.broadcast_to(np.asarray(r, float), (3,)); P, F = [(0, -1, 0)], []
    for i in range(1, m):
        b = math.pi * i / m - math.pi / 2
        for k in range(n): a = 2 * math.pi * (k + .5 * (i % 2)) / n; P.append((math.cos(b) * math.cos(a), math.sin(b), math.cos(b) * math.sin(a)))
    P.append((0, 1, 0)); P = np.array(P, float); L = len(P) - 1
    for k in range(n): F.append((0, 1 + k, 1 + (k + 1) % n)); F.append((L, L - n + (k + 1) % n, L - n + k))
    for i in range(m - 2):
        for k in range(n): a, b = 1 + i * n + k, 1 + i * n + (k + 1) % n; F += [(a, a + n, b), (b, a + n, b + n)]
    d = P.copy(); q = P * r
    if bosse: q = q * (1 + bosse * (fbm3(d * f + np.asarray(c)) - .5) * 2)[:, None]
    ao = ao if np.ndim(ao) == 0 else np.interp(d[:, 1], [-1, 1], ao); col = np.asarray(col, float)
    if col.ndim == 2: col = col[0] + (col[1] - col[0]) * lisse(-1, 1, d[:, 1])[:, None]
    F = np.array(F); g = np.cross(q[F[:, 1]] - q[F[:, 0]], q[F[:, 2]] - q[F[:, 0]]); inv = np.einsum('ij,ij->i', g, d[F[:, 0]] + d[F[:, 1]] + d[F[:, 2]]) < 0; F[inv] = F[inv][:, ::-1]
    n_ = normales(q, F); M.ajouter(q @ np.asarray(R).T + c, F, n_ @ np.asarray(R).T, col, ao, j=None if os is None else np.tile([os, 0, 0, 0], (len(q), 1))); return M

# ------------------------------------------------------------------ feuillage découpé dans l'atlas (4 × 4 cases)
def uvc(case, u, v): m = .006; return np.c_[(case % 4 + m + np.asarray(u) * (1 - 2 * m)) / 4, (case // 4 + m + np.asarray(v) * (1 - 2 * m)) / 4]
def carte(M, c, dx, dy, t, case, col, nor, ao=1.):
    """rectangle de feuillage : c centre, dx et dy axes unitaires, t demi-taille, nor : normale commune ou fonction du point"""
    dx, dy = np.asarray(dx) * t, np.asarray(dy) * t; p = np.array([c - dx - dy, c + dx - dy, c + dx + dy, c - dx + dy]); n = nor(p) if callable(nor) else np.tile(nor, (4, 1)); col = np.asarray(col, float); M.ajouter(p, [(0, 1, 2), (0, 2, 3)], n, col, ao, uvc(case, [0, 1, 1, 0], [1, 1, 0, 0])); return M
def fronde(M, base, az, el, long, larg, chute, case, col, seg=7, pli=.35, ao=(.75, 1.), roulis=0., bout=0.):
    """palme ou fougère : ruban plié en gouttière qui retombe sous son poids"""
    d = np.array([math.cos(az) * math.cos(el), math.sin(el), math.sin(az) * math.cos(el)]); lat = np.array([-math.sin(az), 0, math.cos(az)]); P, U, N_, A, C = [], [], [], [], []; col = np.asarray(col, float); c2 = col if col.ndim == 1 else None; p = np.array(base, float); e = el
    for i in range(seg + 1):
        t = i / seg; dd = np.array([math.cos(az) * math.cos(e), math.sin(e), math.sin(az) * math.cos(e)]); up = norm(np.cross(lat, dd)); up = up if up[1] >= -.2 else -up; l2 = math.cos(roulis) * lat + math.sin(roulis) * up; w = larg * .5
        for s in (-1, 0, 1): P.append(p + l2 * s * w - up * abs(s) * w * pli); U.append((s * .5 + .5, 1 - t)); N_.append(norm(up * .8 + l2 * s * .35 + np.array([0, .45, 0]))); A.append(ao[0] + (ao[1] - ao[0]) * min(1, t * 2)); C.append(c2 if c2 is not None else col[0] + (col[1] - col[0]) * t)
        p = p + dd * long / seg; e -= chute / seg * (.5 + 1.1 * t)
    F = [];
    for i in range(seg):
        for k in range(2): a = i * 3 + k; F += [(a, a + 1, a + 3), (a + 1, a + 4, a + 3)]
    U = np.array(U); M.ajouter(P, F, np.array(N_), np.array(C), np.array(A), uvc(case, U[:, 0], U[:, 1])); return M

# ------------------------------------------------------------------ sculpture par champs de distance
class Sculpture:
    """formes fondues ensemble comme de l'argile : chacune porte sa couleur et, pour les personnages, son os"""
    def __init__(s): s.l = []
    def _a(s, f, lo, hi, col, k, op, os): s.l.append((f, np.asarray(lo, float), np.asarray(hi, float), None if col is None else np.asarray(col, float), k, op, os)); return s
    def cone(s, a, b, ra, rb=None, col=None, k=.02, op='+', os=0):
        """capsule de rayon ra en a, rb en b"""
        a, b = np.asarray(a, float), np.asarray(b, float); rb = ra if rb is None else rb; R = max(ra, rb); ba = b - a; L = max(np.dot(ba, ba), 1e-12)
        def f(p): t = np.clip(((p - a) @ ba) / L, 0, 1); return np.linalg.norm(p - a - t[..., None] * ba, axis=-1) - (ra + (rb - ra) * t)
        return s._a(f, np.minimum(a, b) - R, np.maximum(a, b) + R, col, k, op, os)
    def oeuf(s, c, r, col=None, k=.02, R=ID, op='+', os=0):
        c = np.asarray(c, float); r = np.broadcast_to(np.asarray(r, float), (3,)); R = np.asarray(R); m = np.abs(R) @ r
        def f(p): q = (p - c) @ R; k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1); return np.where(k1 > 1e-9, k0 * (k0 - 1) / np.maximum(k1, 1e-9), -r.min())
        return s._a(f, c - m, c + m, col, k, op, os)
    def pave(s, c, t, ar=.01, col=None, k=.02, R=ID, op='+', os=0):
        c = np.asarray(c, float); h = np.asarray(t, float) / 2 - ar; R = np.asarray(R); m = np.abs(R) @ (h + ar)
        def f(p): q = np.abs((p - c) @ R) - h; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - ar
        return s._a(f, c - m, c + m, col, k, op, os)
    def anneau(s, c, r, e, col=None, k=.02, R=ID, op='+', os=0, ovale=1.):
        c = np.asarray(c, float); R = np.asarray(R)
        def f(p): q = (p - c) @ R; q = q * np.array([1, 1, 1 / ovale]); return np.hypot(np.hypot(q[..., 0], q[..., 2]) - r, q[..., 1]) - e
        return s._a(f, c - (r + e) * max(1, ovale), c + (r + e) * max(1, ovale), col, k, op, os)
    def libre(s, f, lo, hi, col=None, k=.02, op='+', os=0): return s._a(f, lo, hi, col, k, op, os)
    def mailler(s, pas, cible=None, bruit=None, lissage=0, occl=None, marge=3):
        pos = [e for e in s.l if e[5] == '+']; lo = np.min([e[1] for e in pos], 0) - pas * marge; hi = np.max([e[2] for e in pos], 0) + pas * marge; nb = np.ceil((hi - lo) / pas).astype(int) + 1; ax = [lo[i] + np.arange(nb[i]) * pas for i in range(3)]; D = np.full(tuple(nb), 1e3, 'f4')
        for f, a, b, col, k, op, os in s.l:
            m = max(k * 3, pas * 3); i0 = np.clip(np.floor((a - m - lo) / pas).astype(int), 0, nb - 1); i1 = np.clip(np.ceil((b + m - lo) / pas).astype(int) + 1, 1, nb)
            if (i1 <= i0).any(): continue
            sl = tuple(slice(i0[q], i1[q]) for q in range(3)); G = np.stack(np.meshgrid(*[ax[q][sl[q]] for q in range(3)], indexing='ij'), -1); d = f(G); D0 = D[sl]
            if op == '+': h = np.clip(.5 + .5 * (D0 - d) / max(k, 1e-6), 0, 1); D[sl] = np.where(D0 > 900, d, D0 * (1 - h) + d * h - k * h * (1 - h))
            elif op == '-': h = np.clip(.5 - .5 * (D0 + d) / max(k, 1e-6), 0, 1); D[sl] = D0 * (1 - h) - d * h + k * h * (1 - h)
        if bruit: G = np.stack(np.meshgrid(*ax, indexing='ij'), -1); D += bruit(G)
        v, f, _, _ = marching_cubes(D, 0, spacing=(pas,) * 3); v = v + lo; f = f[:, ::-1] if np.einsum('ij,ij->i', np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), v[f[:, 0]]).sum() < 0 else f
        if cible and len(f) > cible or lissage: v, f = blender(v, f, cible, lissage)
        s.v, s.f = v, f; return s.colorier(v, f, occl)
    def colorier(s, v, f, occl=None):
        pos = [(e[0], e[3], e[4], e[6]) for e in s.l if e[3] is not None and e[5] in '+p']; W = np.zeros(len(v)); C = np.zeros((len(v), 3)); ds = np.stack([p[0](v) for p in pos], 1); best = ds.min(1)
        for q, (_, col, k, _) in enumerate(pos): w = np.exp(-(ds[:, q] - best) / max(k * .22, .0012)); W += w; C += w[:, None] * col
        n = normales(v, f); M = Maille(); ao = occlusion(v, n, [(v, f)], occl or .35) if occl != 0 else 1.; M.ajouter(v, f, n, C / W[:, None], ao); s.ds = ds; s.pos = pos; return M

def poids_os(v, segments, douceur=.035):
    """poids de déformation : distance à chaque os (segment avec rayon), les 4 plus proches"""
    d = []
    for a, b, r in segments: a, b = np.asarray(a, float), np.asarray(b, float); ba = b - a; t = np.clip(((v - a) @ ba) / max(ba @ ba, 1e-9), 0, 1); d.append(np.linalg.norm(v - a - t[:, None] * ba, axis=1) - r)
    d = np.stack(d, 1); w = np.exp(-(d - d.min(1, keepdims=True)) / douceur); j = np.argsort(-w, 1)[:, :4]; w = np.take_along_axis(w, j, 1); w[w < .02] = 0; return j, w / w.sum(1, keepdims=True)

def _objet(v, f):
    me = bpy.data.meshes.new('t'); me.from_pydata(np.asarray(v).tolist(), [], np.asarray(f).tolist()); ob = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(ob); return ob
def _lire(ob):
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); me = ev.to_mesh(); me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); f = np.empty(len(me.loop_triangles) * 3, dtype=np.int32); me.loop_triangles.foreach_get('vertices', f); ev.to_mesh_clear(); m = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(m); return v.reshape(-1, 3), f.reshape(-1, 3).astype(int)
def blender(v, f, cible=None, lissage=0, subdiv=0):
    ob = _objet(v, f)
    if lissage: m = ob.modifiers.new('l', 'LAPLACIANSMOOTH'); m.iterations = lissage; m.lambda_factor = .5
    if subdiv: m = ob.modifiers.new('s', 'SUBSURF'); m.levels = subdiv
    if cible and len(f) * 4 ** subdiv > cible: m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = cible / (len(f) * 4 ** subdiv)
    return _lire(ob)
_rayons = norm(np.random.default_rng(5).normal(size=(48, 3)))
def occlusion(v, n, scene, portee=.5, force=.85, nb=24, sol=False):
    """part de ciel visible autour de chaque sommet, par lancer de rayons Blender"""
    P = np.vstack([s[0] for s in scene]); F = []; k = 0
    for s in scene: F.append(np.asarray(s[1]) + k); k += len(s[0])
    if sol: q = np.abs(P).max() * 3; P = np.vstack([P, [[-q, 0, -q], [q, 0, -q], [q, 0, q], [-q, 0, q]]]); F.append(np.array([[k, k + 1, k + 2], [k, k + 2, k + 3]]))
    T = BVHTree.FromPolygons(P.tolist(), np.vstack(F).tolist()); o = np.zeros(len(v)); R = _rayons[:nb]
    for i in range(len(v)):
        ni = n[i]; p = Vector(v[i] + ni * portee * .012); s = 0.
        for r in R:
            d = r + ni * 1.05; h = T.ray_cast(p, Vector(d), portee)
            if h[0] is not None: s += 1 - h[3] / portee
        o[i] = s / nb
    return np.clip(1 - o * force * 1.25, .12, 1)
def ombrer(M, portee=.8, force=.85, nb=20, sol=False, autres=()):
    """applique l'occlusion à toute une maille déjà assemblée"""
    t = M.tab(); a = occlusion(t['p'], t['n'], [(t['p'], t['f'])] + list(autres), portee, force, nb, sol); k = 0
    for i, c in enumerate(M.c): m = len(c); c = c.copy(); c[:, 3] *= a[k:k + m]; M.c[i] = c; k += m
    return M

# ------------------------------------------------------------------ export
class Export:
    """écrit un .glb compressé : objets nommés, un ou plusieurs matériaux, squelettes et repères vides"""
    def __init__(s): s.noeuds, s.mailles, s.mats, s.acc, s.vues, s.bin, s.skins, s.racines, s.total = [], [], [], [], [], bytearray(), [], [], 0
    def _acc(s, a, comp, typ, normalise=False, cible=None, bornes=False):
        while len(s.bin) % 4: s.bin.append(0)
        o = len(s.bin); s.bin += a.tobytes(); v = dict(buffer=0, byteOffset=o, byteLength=a.nbytes);
        if cible: v['target'] = cible
        s.vues.append(v); d = dict(bufferView=len(s.vues) - 1, componentType=comp, count=len(a) if a.ndim > 1 or typ == 'SCALAR' else len(a), type=typ)
        if normalise: d['normalized'] = True
        if bornes: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
        s.acc.append(d); return len(s.acc) - 1
    def _mat(s, n):
        if n not in s.mats: s.mats.append(n)
        return s.mats.index(n)
    def _prim(s, M, mat, peau):
        t = M.tab() if isinstance(M, Maille) else M
        p, n, c, u, f = t['p'], t['n'], t['c'], t['u'], t['f']
        if mat == 'bois': u = np.where(u[:, :1] < -.5, np.c_[p[:, 0] + .37 * p[:, 2] + 20, p[:, 1] + 20], u)   # fil du bois
        elif mat not in ('plante', 'jardin', 'voile', 'souple') and not peau: u = np.full_like(u, -1.) if mat != 'image' else u
        b = np.zeros((len(p), 4), 'i1'); b[:, :3] = np.round(norm(n) * 127); s.total += len(f)
        at = dict(POSITION=s._acc(p.astype('<f4'), 5126, 'VEC3', bornes=True, cible=34962), NORMAL=s._acc(np.round(np.c_[norm(n), np.zeros(len(n))] * 1.)[:, :3].astype('<f4') if False else norm(n).astype('<f4'), 5126, 'VEC3', cible=34962), COLOR_0=s._acc(np.round(np.clip(c, 0, 1) * 65535).astype('<u2'), 5123, 'VEC4', True, 34962))
        if (u > -.5).any(): at['TEXCOORD_0'] = s._acc(u.astype('<f4'), 5126, 'VEC2', cible=34962)
        if peau: at['JOINTS_0'] = s._acc(t['j'].astype('u1'), 5121, 'VEC4', cible=34962); at['WEIGHTS_0'] = s._acc(np.round(t['w'] * 65535).astype('<u2'), 5123, 'VEC4', True, 34962)
        ix = f.reshape(-1); ix = ix.astype('<u2') if len(p) < 65535 else ix.astype('<u4'); return dict(attributes=at, indices=s._acc(ix, 5123 if len(p) < 65535 else 5125, 'SCALAR', cible=34963), material=s._mat(mat))
    def objet(s, nom, parts, pos=(0, 0, 0), parent=None, skin=None, extras=None, q=None):
        """parts : {matériau: Maille}"""
        pr = [s._prim(M, m, skin is not None) for m, M in parts.items() if (M.nb() if isinstance(M, Maille) else len(M['f']))]; d = dict(name=nom, translation=list(map(float, pos)))
        if pr: s.mailles.append(dict(name=nom, primitives=pr)); d['mesh'] = len(s.mailles) - 1
        if skin is not None: d['skin'] = skin
        if extras: d['extras'] = extras
        if q is not None: d['rotation'] = list(map(float, q))
        return s._noeud(d, parent)
    def _noeud(s, d, parent):
        s.noeuds.append(d); i = len(s.noeuds) - 1
        if parent is None: s.racines.append(i)
        else: s.noeuds[parent].setdefault('children', []).append(i)
        return i
    def repere(s, nom, pos=(0, 0, 0), parent=None, extras=None): d = dict(name=nom, translation=list(map(float, pos))); d.update(dict(extras=extras) if extras else {}); return s._noeud(d, parent)
    def squelette(s, os, parent=None, prefixe=''):
        """os : [(nom, parent ou None, position monde au repos)] ; renvoie l'index de peau"""
        idx = {}; pos = {n: np.asarray(p, float) for n, _, p in os}
        for n, pa, p in os: idx[n] = s.repere(prefixe + n, pos[n] - (pos[pa] if pa else 0), idx[pa] if pa else parent)
        ib = np.zeros((len(os), 16), '<f4')
        for i, (n, _, p) in enumerate(os): m = np.eye(4); m[:3, 3] = -pos[n]; ib[i] = m.T.reshape(-1)
        s.skins.append(dict(joints=[idx[n] for n, _, _ in os], inverseBindMatrices=s._acc(ib, 5126, 'MAT4'))); return len(s.skins) - 1
    def ecrire(s, nom):
        j = dict(asset=dict(version='2.0', generator='outils/blender'), scene=0, scenes=[dict(nodes=s.racines)], nodes=s.noeuds, meshes=s.mailles, materials=[dict(name=m, doubleSided=True) for m in s.mats], accessors=s.acc, bufferViews=s.vues, buffers=[dict(byteLength=len(s.bin))])
        if s.skins: j['skins'] = s.skins
        t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); b = bytes(s.bin) + b'\0' * (-len(s.bin) % 4); g = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(t) + 8 + len(b)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(b), 0x004E4942) + b
        z = gzip.compress(g, 9, mtime=0); open(os.path.join(SORTIE, nom + '.glbz'), 'wb').write(z); print(f'{nom} : {len(s.mailles)} objets, {s.total} triangles, {len(z) // 1024} Ko')
