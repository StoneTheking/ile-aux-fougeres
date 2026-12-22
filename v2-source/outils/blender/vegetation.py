"""Végétation, rochers et trésors de plage. Chaque espèce : variantes _0, _1… et niveaux L0 (près), L1, L2 (loin)."""
import sys; from commun import *
R = np.random.default_rng

ECORCE, ECORCE2, ECORCE_G = lin('#8a6a4c'), lin('#5d4636'), lin('#8d8378')
ancres = {}

def houppier(M, blobs, case, teintes, nb, taille, g, coeur=.70, frange=.25, bas=None, tri=(10, 6)):
    """couronne : pour chaque touffe (centre, rayons), un coeur sombre et des bouquets de feuilles tournés vers l'extérieur"""
    r = R(g); t0, t1, t2 = teintes; ys = [b[0][1] - b[1][1] for b in blobs] + [b[0][1] + b[1][1] for b in blobs]; y0, y1 = min(ys), max(ys); cen = np.mean([b[0] for b in blobs], 0)
    for (c, ra) in blobs:
        c, ra = np.asarray(c, float), np.asarray(ra, float); boule(M, ra * coeur, c, np.array([t0 * .55, t0 * .95]), *tri, ao=(.45, .8), bosse=.16, f=1.4)
        n = max(3, int(nb * (ra[0] * ra[2]) ** .5)); k = np.arange(n) + .5; ph = np.arccos(1 - 2 * k / n * .93); th = math.pi * (1 + 5 ** .5) * k + r.random() * 6
        D = np.c_[np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)]
        for d in D:
            d = norm(d + r.normal(size=3) * .16); p = c + d * ra * (.74 + .24 * r.random() + frange * r.random() ** 3); nrm = norm(d * .75 + norm(p - cen) * .5 + np.array([0, .28, 0]) + r.normal(size=3) * (.30 if case == 2 else .52)); axe = norm(np.cross(nrm + r.normal(size=3) * .35, [0, 1, 0]) + 1e-6); hau = norm(np.cross(axe, nrm)); a = r.random() * 6.28; dx = axe * math.cos(a) + hau * math.sin(a); dy = -axe * math.sin(a) + hau * math.cos(a)
            h = (p[1] - y0) / (y1 - y0 + 1e-6); e = .5 + .5 * d[1]; co = t0 + (t1 - t0) * lisse(.05, .75, .55 * h + .45 * e); co = co + (t2 - co) * lisse(.62, 1.05, .5 * h + .5 * e + r.random() * .22 - .05); co = co * (.88 + .24 * r.random())
            enf = min((np.linalg.norm((p - np.asarray(b[0])) / np.asarray(b[1])) for b in blobs if b[0] is not c), default=9); oc = (.50 + .50 * lisse(-.1, .7, .5 * h + .5 * e)) * (1. if enf > .92 else .55); carte(M, p, dx, dy, taille * (.82 + .36 * r.random()), case, co, lambda q, c=c: norm((q - c) / ra * .85 + norm(q - cen) * .35 + np.array([0, .22, 0])), oc)
    return M

def tronc(M, pts, r0, r1, col, col2, n=9, contreforts=0, bruit=.10, g=0, evase=1.5, seg=9):
    pts = np.asarray(pts, float); t = np.linspace(0, 1, len(pts)); q = np.linspace(0, 1, seg); from scipy.interpolate import CubicSpline
    ch = CubicSpline(t, pts)(q) if len(pts) > 2 else pts[0] + (pts[-1] - pts[0]) * q[:, None]; rr = r0 + (r1 - r0) * q ** .8; rr = rr * (1 + (evase - 1) * np.exp(-q * 9)); c = col + (col2 - col) * q[:, None]; tube(M, ch, rr, c, n, ao=.55 + .45 * lisse(0, .25, q), bruit=bruit, bout=(False, True))
    for k in range(contreforts):
        a = k / contreforts * 2 * math.pi + g; d = np.array([math.cos(a), 0, math.sin(a)]); L = r0 * (3.0 + .8 * math.sin(k * 5 + g)); H = r0 * (4.6 + 1.2 * math.cos(k * 3 + g)); lat = np.array([-d[2], 0, d[0]]); P, F, A = [], [], []; m = 6
        for i in range(m + 1):
            s = i / m; x = r0 * .55 + L * s; y = H * (1 - s) ** 2.1 + .02; w = r0 * .20 * (1 - .35 * s)
            for y_, w_ in ((-.35, w * 1.5), (y, w)): P += [d * x + lat * w_ + [0, y_, 0], d * x - lat * w_ + [0, y_, 0]]; A += [.45 + .25 * (y_ > 0)] * 2
        for i in range(m): b = i * 4; F += [(b, b + 2, b + 4), (b + 2, b + 6, b + 4), (b + 1, b + 5, b + 3), (b + 3, b + 5, b + 7), (b + 2, b + 3, b + 6), (b + 3, b + 7, b + 6)]
        e = m * 4; F += [(e, e + 2, e + 1), (e + 1, e + 2, e + 3)]; P = np.array(P); F = np.array(F); nn = normales(P, F); s_ = np.sign(np.einsum('ij,ij->i', nn, np.where(np.arange(len(P))[:, None] % 2 == 0, lat, -lat) + [0, .3, 0] + d * .2)); M.ajouter(P, F, nn * s_[:, None], col * .95, np.array(A))
    return ch

def branche(M, a, b, r0, r1, col, courbe=.15, n=6): a, b = np.asarray(a, float), np.asarray(b, float); m = (a + b) / 2 + np.array([0, -courbe * np.linalg.norm(b - a), 0]); q = np.linspace(0, 1, 5)[:, None]; tube(M, (1 - q) ** 2 * a + 2 * q * (1 - q) * m + q ** 2 * b, r0 + (r1 - r0) * q[:, 0], col, n, ao=.7, bout=(False, True))

VERTS = (lin('#2f6a2b'), lin('#69a636'), lin('#d3d552')); JUNGLE = (lin('#1c5533'), lin('#3f8c37'), lin('#a9c645')); ROSES = (lin('#f09cc4'), lin('#ffcbe2'), lin('#fff6fa')); POMMIER = (lin('#3a7532'), lin('#7ab440'), lin('#d9dd68')); AGRUME = (lin('#1f5d33'), lin('#478f35'), lin('#a8c74a')); PIN = (lin('#17443a'), lin('#2f7552'), lin('#86b060'))
def niv(L, a, b, c): return (a, b, c)[L]

def feuillu(v, L):
    M = Maille(); r = R(100 + v); H = [3.3, 3.8, 2.9][v]; lean = r.normal(size=2) * .35; ch = tronc(M, [(0, -.3, 0), (lean[0] * .3, H * .45, lean[1] * .3), (lean[0], H, lean[1])], .27, .17, ECORCE, ECORCE2, niv(L, 9, 6, 4), g=v, seg=niv(L, 9, 5, 3)); top = ch[-1]; B = []; nb = [5, 6, 4][v]
    for k in range(nb):
        a = k / nb * 6.283 + r.random() * .6; d = 1.5 + .7 * r.random(); c = top + np.array([math.cos(a) * d, .5 + 1.1 * r.random(), math.sin(a) * d]); s = 1.15 + .5 * r.random(); B.append((c, np.array([s, s * .82, s])))
        if L < 2: branche(M, ch[-2 if L == 0 else -1], c + [0, -.2, 0], .11, .05, ECORCE2, n=niv(L, 6, 4, 3))
    B.append((top + [0, 1.9, 0], np.array([1.7, 1.35, 1.7]))); houppier(M, B, 0, VERTS, niv(L, 23, 9, 4), niv(L, .60, .95, 1.4), v + 7, coeur=niv(L, .72, .78, .92), tri=niv(L, (10, 6), (7, 5), (6, 4))); return M

def jungle(v, L):
    M = Maille(); r = R(200 + v); H = [8.6, 10.5, 7.4][v]; q = r.normal(size=2) * .6; ch = tronc(M, [(0, -.5, 0), (q[0] * .4, H * .4, -q[1] * .3), (q[0], H, q[1])], .52, .27, lin('#9a8468'), lin('#6b5542'), niv(L, 11, 7, 5), contreforts=niv(L, 5, 4, 0), g=v * 1.7, evase=1.35, seg=niv(L, 11, 6, 3)); top = ch[-1]; B = []; nb = [6, 7, 5][v]
    for k in range(nb):
        a = k / nb * 6.283 + r.random() * .5; d = 2.5 + 1.0 * r.random(); c = top + np.array([math.cos(a) * d, .6 + 1.4 * r.random(), math.sin(a) * d]); s = 1.75 + .6 * r.random(); B.append((c, np.array([s, s * .55, s])))
        if L < 2: branche(M, ch[-2], c + [0, -.35, 0], .20, .07, lin('#6b5542'), .10, niv(L, 6, 4, 3))
    B.append((top + [0, 2.4, 0], np.array([2.5, 1.2, 2.5]))); bas = top * .72; a = r.random() * 6; c = bas + np.array([math.cos(a) * 1.8, .4, math.sin(a) * 1.8]); B.append((c, np.array([1.05, .6, 1.05])));
    if L < 2: branche(M, bas, c, .12, .05, lin('#6b5542'))
    houppier(M, B, 1, JUNGLE, niv(L, 17, 7, 3), niv(L, .98, 1.45, 2.1), v + 17, coeur=niv(L, .74, .8, .95), tri=niv(L, (10, 6), (7, 5), (6, 4)))
    if L < 2:  # lianes à feuilles
        for k in range(niv(L, 7, 4, 0)):
            a = k * 2.39 + v; d = 1.2 + 2.4 * r.random(); p = top + np.array([math.cos(a) * d, .1, math.sin(a) * d]); l = 2.6 + 3.8 * r.random(); w = .34; an = r.random() * 3.14
            for e in range(1 if L else 2): an2 = an + e * 1.57; dx = np.array([math.cos(an2), 0, math.sin(an2)]); q_ = np.array([p - dx * w, p + dx * w, p + dx * w - [0, l, 0], p - dx * w - [0, l, 0]]); M.ajouter(q_, [(0, 1, 2), (0, 2, 3)], norm(np.array([math.sin(an2), .8, -math.cos(an2)])), JUNGLE[1] * .95, .85, uvc(11, [0, 1, 1, 0], [0, 0, 1, 1]))
    return M

def fruitier(nom, v, L):
    M = Maille(); P = dict(cerisier=(300, ROSES, 2, 2.1, 1.22, .43), pommier=(320, POMMIER, 0, 1.6, 1.15, .52), oranger=(340, AGRUME, 0, 1.45, 1.05, .50), citronnier=(360, AGRUME, 0, 1.35, 1.0, .48))[nom]; r = R(P[0] + v); H = P[3]; e = r.normal(size=2) * .25; ec = lin('#5b3a3a') if nom == 'cerisier' else ECORCE; ch = tronc(M, [(0, -.25, 0), (e[0] * 1.4, H * .5, e[1] * 1.4), (e[0], H, e[1])], .21, .15, ec, ec * .7, niv(L, 8, 6, 4), g=v, seg=niv(L, 8, 5, 3)); top = ch[-1]; B = []; nb = 9 if nom == 'cerisier' else 5
    for k in range(nb):
        a = k / nb * 6.283 + r.random() * .5; d = ([1.35, 2.45][k % 2] if nom == 'cerisier' else 1.0) * (.8 + .4 * r.random()); c = top + np.array([math.cos(a) * d, (.95 - .5 * (k % 2) if nom == 'cerisier' else .45) + .75 * r.random(), math.sin(a) * d]); s = P[4] * (.78 + .3 * r.random()); B.append((c, np.array([s, s * (.62 if nom == 'cerisier' else .85), s])))
        if L < 2: branche(M, ch[-2 if L == 0 else -1], c + [0, -.15, 0], .095, .04, ec * .75, .22 if nom == 'cerisier' else .1, niv(L, 6, 4, 3))
    B.append((top + [0, 1.35, 0], np.array([P[4] * 1.25, P[4] * .8, P[4] * 1.25]))); houppier(M, B, P[2], P[1], niv(L, 27, 10, 4), niv(L, P[5], P[5] * 1.7, P[5] * 2.7), v + 27, frange=.12 if nom == 'cerisier' else .25, coeur=niv(L, .60 if nom == 'cerisier' else .70, .74, .92), tri=niv(L, (10, 6), (7, 5), (6, 4)))
    if L == 0:  # points d'accroche des fruits, au bord des touffes, visibles et atteignables
        A = []
        for _ in range(900):
            c, ra = B[int(r.random() * len(B))]; d = norm(r.normal(size=3)); d[1] = -abs(d[1]) * .8 + .1; d = norm(d); p = c + d * ra * 1.02
            if any(np.linalg.norm((p - b[0]) / b[1]) < .93 for b in B) or any(np.linalg.norm(p - q) < .42 for q in A) or p[1] < .9: continue
            A.append(p)
            if len(A) >= (22 if nom == 'cerisier' else 15): break
        ancres[f'{nom}_{v}'] = [[round(float(x), 3) for x in p] for p in A]
    return M

def palmier(v, L):
    M = Maille(); r = R(400 + v); H = [6.6, 6.0, 5.6][v]; pts = [[(0, -.4, 0), (.15, H * .35, 0), (.5, H * .7, .05), (.95, H, 0)], [(0, -.4, 0), (1.0, H * .28, .1), (2.3, H * .62, .1), (3.4, H, 0)], [(0, -.4, 0), (1.5, H * .16, .1), (2.7, H * .42, -.2), (2.5, H * .74, -.1), (3.0, H, 0)]][v]
    from scipy.interpolate import CubicSpline; n = niv(L, 40, 15, 6); q = np.linspace(0, 1, n); ch = CubicSpline(np.linspace(0, 1, len(pts)), np.array(pts, float))(q); an = (np.arange(n) % 2) if L < 2 else np.zeros(n) + .5; rr = (.185 - .075 * q) * (1 + .75 * np.exp(-q * 13)) * (1 + .10 * an * (L < 1)); c = lin('#d9b886') + (lin('#a06a3c') - lin('#d9b886')) * an[:, None] * .85; c = c * (1 - .25 * lisse(.8, 1, q)[:, None]); tube(M, ch, rr, c, niv(L, 9, 6, 4), ao=(.6 + .4 * lisse(0, .12, q)) * (1 - .45 * lisse(.86, 1, q)), bout=(False, True)); t = ch[-1]
    if L == 0:
        for k in range(5): a = k * 1.35; boule(M, (.13, .15, .13), t + [math.cos(a) * .2, -.22 - .05 * (k % 2), math.sin(a) * .2], lin('#6b4a2c'), 8, 6, ao=.75)
    nb = niv(L, 15, 11, 7)
    for k in range(nb):
        a = k * 2.399 + v; e = .95 - 1.05 * (k / nb) + r.normal() * .06; lo = (2.9 + .5 * r.random()) * (1 if k < nb * .8 else .85); j = .80 + .28 * r.random(); fronde(M, t + [math.cos(a) * .06, .02, math.sin(a) * .06], a, e, lo, niv(L, 1.25, 1.4, 1.9), 1.75 + .4 * r.random(), 4, np.array([[j * .92, j, j * .9], [j * 1.05, j * 1.02, j * .8]]), niv(L, 8, 5, 3), .34, (.55, 1.), r.normal() * .22)
    return M

def pin(v, L):
    """pin colonnaire : fût droit, étages serrés de branches courtes qui retombent"""
    M = Maille(); r = R(500 + v); H = [11.5, 9.5, 13.5][v]; e = r.normal(size=2) * .25; ch = tronc(M, [(0, -.4, 0), (e[0], H * .5, e[1]), (e[0] * .5, H * .98, e[1] * .5)], .26, .04, lin('#7d5a48'), lin('#54402f'), niv(L, 8, 6, 4), g=v, seg=niv(L, 9, 5, 3)); et = niv(L, 13, 8, 5)
    for i in range(et):
        t = i / (et - 1); y = H * (.17 + .81 * t); R0 = (1.75 * (1 - t) ** .75 + .28) * (1 + .1 * math.sin(i * 2.1 + v)); ce = np.array([np.interp(y, ch[:, 1], ch[:, 0]), y, np.interp(y, ch[:, 1], ch[:, 2])]); n = max(4, int(niv(L, 9, 6, 4) * (1 - .4 * t))); a0 = i * .9
        ht = H * .81 / et; p = [(R0 * .72, y - ht * .42), (R0 * .52, y - ht * .1), (R0 * .15, y + ht * .55)]; tour(M, [(a, b - ce[1]) for a, b in p], np.array([PIN[0] * .55, PIN[0] * .9, PIN[1] * .8]), niv(L, 8, 6, 5), ce, ao=(.42, .7, .85))
        for k in range(n):
            a = a0 + k / n * 6.283 + r.normal() * .1; d = np.array([math.cos(a), 0, math.sin(a)]); la = np.array([-d[2], 0, d[0]]); pe = .55 + .25 * r.random(); dy = norm(d * math.cos(pe) - np.array([0, math.sin(pe), 0])); nn = norm(d * .7 + [0, .75, 0]); co = PIN[0] + (PIN[1] - PIN[0]) * (.35 + .65 * t); co = co + (PIN[2] - co) * lisse(.5, 1.1, t * .5 + r.random() * .55); s = max(R0 * .62, .34) * niv(L, 1., 1.25, 1.55); carte(M, ce + d * R0 * .62 + [0, -.12 * R0, 0], la, -dy, s, 3, co, lambda q, ce=ce: norm((q - ce) * [1, .25, 1] + np.array([0, .55, 0])), .62 + .38 * t)
    if L < 2: carte(M, np.array([ch[-1][0], H + .1, ch[-1][2]]), np.array([1., 0, 0]), np.array([0, -1., 0]), .42, 3, PIN[2], np.array([0, 1., 0])); carte(M, np.array([ch[-1][0], H + .1, ch[-1][2]]), np.array([0, 0, 1.]), np.array([0, -1., 0]), .42, 3, PIN[2], np.array([0, 1., 0]))
    return M

def fougere_arbre(v, L):
    M = Maille(); r = R(600 + v); H = [3.3, 2.4][v]; ch = tronc(M, [(0, -.3, 0), (.18, H * .5, .1), (.1, H, .2)], .16, .13, lin('#5a4030'), lin('#3f2d22'), niv(L, 9, 6, 4), bruit=.30, g=v, seg=niv(L, 13, 6, 3)); t = ch[-1]; nb = niv(L, 15, 10, 6)
    for k in range(nb): a = k * 2.399; e = 1.0 - .85 * (k / nb); j = .85 + .3 * r.random(); fronde(M, t, a, e, 2.15 + .35 * r.random(), niv(L, 1.05, 1.2, 1.6), 1.55 + .3 * r.random(), 15, np.array([lin('#2f7a3a') * j, lin('#9cc84c') * j]), niv(L, 8, 5, 3), .22, (.5, 1.))
    if L == 0:
        for k in range(4): a = k * 1.57 + .4; q = np.linspace(0, 1, 10); s = .13 * (1 - q * .72); an = q * 7.5; tube(M, np.c_[t[0] + math.cos(a) * (.05 + .15 * q) + math.cos(a) * np.sin(an) * s, t[1] + .55 * lisse(0, .5, q) + (np.cos(an)) * s, t[2] + math.sin(a) * (.05 + .15 * q) + math.sin(a) * np.sin(an) * s], .022 * (1 - q * .6), lin('#8db04a'), 5)
    return M

def bananier(v, L):
    M = Maille(); r = R(700 + v); n = [2, 3][v]
    for s in range(n):
        a = s * 2.2 + v; b = np.array([math.cos(a) * .45, 0, math.sin(a) * .45]) * (s > 0); H = 2.5 - .55 * s; q = np.linspace(0, 1, niv(L, 6, 4, 3)); ch = b + np.c_[.12 * q * math.cos(a), -.2 + (H + .2) * q, .12 * q * math.sin(a)]; tube(M, ch, .15 - .06 * q, lin('#8a9a4a') + (lin('#c0bd66') - lin('#8a9a4a')) * q[:, None], niv(L, 9, 6, 4), ao=.6 + .4 * q); nb = niv(L, 8, 6, 5) - s
        for k in range(nb): e = 1.25 - .95 * k / nb; j = .85 + .3 * r.random(); fronde(M, ch[-1] - [0, .1, 0], a + k * 2.399, e, 1.95 + .4 * r.random(), .78 if L < 2 else 1., 1.5 + .4 * r.random(), 6, np.array([lin('#4f9440') * j, lin('#a5d052') * j]), niv(L, 7, 4, 3), .30, (.6, 1.), r.normal() * .35)
        if s == 0 and L < 2:
            p = ch[-1]; q = np.linspace(0, 1, 7); rg = p + np.c_[.55 * np.sin(q * 1.9), .22 * np.sin(q * 3.1) - .75 * q ** 2, 0 * q]; tube(M, rg, .03, lin('#7d8f42'), 5); boule(M, (.07, .13, .07), rg[-1] - [0, .10, 0], lin('#7a2c50'), 7, 6)
            for i in range(3):
                for k in range(6): an = k * 1.05 + i * .5; c = p + [.53, -.18 - i * .13, 0]; d = np.array([math.cos(an), 0, math.sin(an)]); w = np.linspace(0, 1, 4)[:, None]; tube(M, c + d * (.04 + .10 * np.sin(w * 2)) + np.c_[w * 0, w * .14, w * 0], .024 * np.sin(w[:, 0] * 2.4 + .5), lin('#e2c23c') * (.8 + .2 * i / 2), 5)
    return M

def bambou(v, L):
    M = Maille(); r = R(800 + v); n = niv(L, [11, 9, 13][v], 8, 5)
    for k in range(n):
        a = k * 2.399; d = .16 * math.sqrt(k) * 1.5; b = np.array([math.cos(a) * d, -.2, math.sin(a) * d]); H = 6.2 + 2.2 * r.random(); o = np.array([math.cos(a), 0, math.sin(a)]) * (.5 + .9 * r.random()); s = niv(L, 15, 6, 3); q = np.linspace(0, 1, s); ch = b + o * q[:, None] ** 2.2 + np.c_[q * 0, q * H, q * 0]; rr = (.062 - .034 * q); an = np.arange(s) % 2; c = lin('#7da23c') + (lin('#c9cf6a') - lin('#7da23c')) * (an[:, None] if L == 0 else .4); tube(M, ch, rr * (1 + .20 * an * (L == 0)), c * (.8 + .35 * r.random()), niv(L, 6, 5, 3), ao=.55 + .45 * q, bout=(False, False))
        for i in range(niv(L, 6, 3, 2)): t = .42 + .58 * (i + r.random()) / niv(L, 6, 3, 2); p = b + o * t ** 2.2 + [0, t * H, 0] + r.normal(size=3) * .12; an_ = r.random() * 6.28; dx = np.array([math.cos(an_), -.25, math.sin(an_)]); nn = norm(np.array([-dx[2] * .5, 1, dx[0] * .5])); j = .8 + .4 * r.random(); carte(M, p + dx * .3, norm(dx), norm(np.cross(nn, norm(dx))), niv(L, .56, .85, 1.25), 7, (lin('#5c9638') + (lin('#c4d65a') - lin('#5c9638')) * t) * j, lambda q_, p=p: norm(q_ - (b + [0, H * .62, 0]) + [0, 1.5, 0]), .6 + .4 * t)
    return M

def buisson(v, L):
    M = Maille(); r = R(900 + v); B = [((math.cos(k * 2.2 + v) * .48, .42 + .1 * r.random(), math.sin(k * 2.2 + v) * .48), np.array([.50, .44, .50]) * (.8 + .35 * r.random())) for k in range(3)] + [((0, .66, 0), np.array([.55, .46, .55]))]; houppier(M, B, 0, [VERTS, POMMIER, (lin('#4c6f2a'), lin('#93a83c'), lin('#dcc95a'))][v], niv(L, 32, 13, 6), niv(L, .30, .46, .68), v + 47, coeur=niv(L, .76, .82, .95), tri=niv(L, (8, 5), (6, 4), (5, 4))); return M
def buisson_jungle(v, L):
    M = Maille(); r = R(950 + v); B = [((math.cos(k * 1.9 + v) * .55, .42 + .2 * r.random(), math.sin(k * 1.9 + v) * .55), np.array([.52, .46, .52]) * (.8 + .4 * r.random())) for k in range(4)]; T = [JUNGLE, (lin('#6e1f2c'), lin('#c03a3a'), lin('#f08a4a'))][v]; houppier(M, B, 1, T, niv(L, 22, 9, 4), niv(L, .44, .68, .95), v + 57, coeur=niv(L, .62, .74, .92), tri=niv(L, (8, 5), (6, 4), (5, 4))); return M
def buisson_baies(v, L):
    M = Maille(); r = R(970); B = [((math.cos(k * 2.1) * .42, .48 + .1 * r.random(), math.sin(k * 2.1) * .42), np.array([.46, .42, .46])) for k in range(3)] + [((0, .72, 0), np.array([.46, .40, .46]))]; houppier(M, B, 0, AGRUME, niv(L, 32, 13, 6), niv(L, .28, .44, .64), 67, tri=niv(L, (8, 5), (6, 4), (5, 4)))
    if L == 0: A = []; [A.append(p) for p in (np.asarray(B[i % 4][0]) + norm(np.array([math.cos(i * 2.4), .25 + .5 * math.sin(i * 1.7), math.sin(i * 2.4)])) * B[i % 4][1] * 1.06 for i in range(26)) if all(np.linalg.norm((p - np.asarray(b[0])) / b[1]) > .94 for b in B)]; ancres['buisson_baies_0'] = [[round(float(x), 3) for x in p] for p in A]
    return M
def fougere(v, L, teintes=(lin('#2e7a34'), lin('#a4cc4c')), case=5, nb0=11, long=.95):
    M = Maille(); r = R(1000 + v); nb = niv(L, nb0, 7, 5)
    for k in range(nb): j = .82 + .32 * r.random(); fronde(M, (0, .02, 0), k * 2.399 + v, 1.12 - .62 * (k / nb) + r.normal() * .05, long * (.8 + .35 * r.random()), niv(L, .46, .54, .7), 1.35 + .35 * r.random(), case, np.array([teintes[0] * j, teintes[1] * j]), niv(L, 6, 4, 2), .22, (.4, 1.))
    return M
def grandes_feuilles(v, L):
    M = Maille(); r = R(1100 + v); nb = niv(L, 9, 6, 4)
    for k in range(nb):
        a = k * 2.399 + v; h = .55 + .55 * (1 - k / nb) + .1 * r.random(); d = np.array([math.cos(a), 0, math.sin(a)]); t = d * (.22 + .28 * k / nb) + [0, h, 0]; q = np.linspace(0, 1, 4)[:, None]
        if L < 2: tube(M, d * .04 * (1 - q) + t * q + d * .08 * np.sin(q * 3.1), .016, lin('#6f9a44'), 4, ao=.6, bout=(False, False))
        s = .34 + .12 * r.random(); T = [(lin('#2c7740'), lin('#7fbf4c')), (lin('#1f5f4a'), lin('#5aa86a'))][v]; j = .85 + .3 * r.random(); fronde(M, t - d * s * .35, a, .12 - .2 * r.random(), s * 2.4, s * 2.05, .95, 8, np.array([T[0] * j, T[1] * j]), niv(L, 4, 3, 2), .30, (.75, 1.), r.normal() * .2)
    return M
def touffe_herbe(M, case, col, h, larg, n, ao=(.45, 1.)):
    for k in range(n): a = k / n * math.pi + .3; d = np.array([math.cos(a), 0, math.sin(a)]); n_ = np.array([0, 1., 0]) + np.array([-d[2], 0, d[0]]) * .25; p = np.array([-d * larg, d * larg, d * larg + [0, h, 0], -d * larg + [0, h, 0]]); M.ajouter(p, [(0, 1, 2), (0, 2, 3)], norm(n_), np.array([col[0], col[0], col[1], col[1]]), [ao[0], ao[0], ao[1], ao[1]], uvc(case, [0, 1, 1, 0], [1, 1, 0, 0]))
    return M
def herbe(v, L): return touffe_herbe(Maille(), 9, [(lin('#3f7a2c'), lin('#a9c648')), (lin('#5b8630'), lin('#d0d060'))][v], [.52, .68][v], .36, niv(L, 4, 3, 2))
def herbe_seche(v, L): return touffe_herbe(Maille(), 10, (lin('#9c8a44'), lin('#ecd488')), .78, .40, niv(L, 4, 3, 2))
def hibiscus(v, L):
    M = Maille(); r = R(1200 + v); B = [((math.cos(k * 2.1) * .34, .40, math.sin(k * 2.1) * .34), np.array([.42, .38, .42])) for k in range(3)] + [((0, .62, 0), np.array([.44, .38, .44]))]; houppier(M, B, 0, AGRUME, niv(L, 30, 12, 6), niv(L, .27, .43, .6), 77 + v, tri=niv(L, (8, 5), (6, 4), (5, 4))); c = [lin('#f2324a'), lin('#ff9a3c')][v]
    for i in range(niv(L, 13, 8, 5)): k = i % 4; d = norm(np.array([math.cos(i * 2.4), .35 + .5 * math.sin(i * 1.3 + 1), math.sin(i * 2.4)])); p = np.asarray(B[k][0]) + d * B[k][1] * 1.12; a = norm(np.cross(d, [0, 1, .1])); carte(M, p, a, np.cross(d, a), niv(L, .115, .14, .19), 14, c * (.85 + .3 * r.random()), norm(d + [0, .5, 0]))
    return M
def marguerites(v, L):
    M = Maille(); r = R(1300)
    if L < 2: touffe_herbe(M, 9, (lin('#3f7a2c'), lin('#86b040')), .26, .24, 2)
    for k in range(niv(L, 11, 7, 4)):
        a = k * 2.399; d = .07 * math.sqrt(k) * 1.6; h = .24 + .16 * r.random(); p = np.array([math.cos(a) * d, h, math.sin(a) * d]);
        if L == 0: tube(M, [(p[0] * .7, 0, p[2] * .7), (p[0], h, p[2])], .004, lin('#5c8f3c'), 3, bout=(False, False))
        n = norm(np.array([math.cos(a) * .35, 1, math.sin(a) * .35]) + r.normal(size=3) * .12); u = norm(np.cross(n, [0, 0, 1])); carte(M, p, u, np.cross(n, u), niv(L, .055, .07, .10), 12, (1, 1, 1), n)
    return M
def lupins(v, L):
    M = Maille(); r = R(1400)
    for k in range(niv(L, 7, 5, 3)):
        a = k * 2.399; d = .11 * math.sqrt(k) * 1.4; p = np.array([math.cos(a) * d, 0, math.sin(a) * d]); h = .62 + .3 * r.random(); t = r.random(); c = np.array([1, 1, 1]) * (1 - t * .3) + np.array([1.0, .55, .8]) * t * .3
        for e in range(2 if L < 2 else 1): an = a + e * 1.57; q = np.array([math.cos(an), 0, math.sin(an)]); w = h * .42; M.ajouter([p - q * w, p + q * w, p + q * w + [0, h, 0], p - q * w + [0, h, 0]], [(0, 1, 2), (0, 2, 3)], np.array([0, 1., 0]), c, [.55, .55, 1, 1], uvc(13, [0, 1, 1, 0], [1, 1, 0, 0]))
    return M

# ------------------------------------------------------------------ rochers taillés à grands plans, arêtes claires
def rocher(v, L, mer=False):
    r = R(1500 + v + 40 * mer); S = Sculpture(); et = [(1., .72, .85), (.8, 1.05, .8), (1.2, .55, .9), (.75, .85, 1.)][v]
    for k in range(4): c = r.normal(size=3) * [.30, .16, .30] * (k > 0) + [0, .22, 0]; t = np.array(et) * (1.5 if k == 0 else .85 + .5 * r.random()); S.pave(c, t, .10, (1, 1, 1), .05, ry(r.random() * 6) @ rx(r.normal() * .35) @ rz(r.normal() * .35))
    for k in range(9):  # entailles planes
        d = norm(r.normal(size=3) + [0, .35, 0]); o = .56 + .14 * r.random(); S.libre(lambda p, d=d, o=o: o * np.mean(et) * 1.05 - p @ d, (-2, -2, -2), (2, 2, 2), None, .015, '-')
    M = S.mailler(.055 if L == 0 else .09, niv(L, 420, 130, 44), occl=0); t = M.tab(); p = t['p'] * (1. if not mer else [1, 1.35, 1]); f = t['f']; q, g, n = facettes(p, f); ns = normales(p, f)[f.ravel()]; n = norm(n * .72 + ns * .28); h = q[:, 1]; b = fbm3(q * 1.3 + v * 7)
    base, cl, ch_ = (lin('#7b7f88'), lin('#a7a39c'), lin('#d9b48c')) if not mer else (lin('#4c5a60'), lin('#86888a'), lin('#c9a684')); c = base + (cl - base) * lisse(.3, .65, b)[:, None]; c = c + (ch_ - c) * (lisse(.45, .75, fbm3(q * .9 + 31 + v))[:, None] * .75)
    ang = np.abs(np.einsum('ij,ij->i', norm(np.repeat(np.cross(q[1::3] - q[0::3], q[2::3] - q[0::3]), 3, 0)), ns)); c = c * (1 + 1.1 * (1 - ang))[:, None]
    if not mer: mo = lisse(.55, .9, n[:, 1]) * lisse(.42, .62, fbm3(q * 2.1 + 5 * v)); c = c + (lin('#6f9438') - c) * mo[:, None] * .8
    else: hu = lisse(.5, .0, h); c = c * (1 - .5 * hu)[:, None] + lin('#3f5a34') * (hu * lisse(.45, .6, b))[:, None] * .5
    if L < 2: ao = occlusion(p, ns[np.argsort(np.unique(f.ravel(), return_index=True)[1])] if False else normales(p, f), [(p, f)], .5, .9, 20, False)[f.ravel()]
    else: ao = np.ones(len(q))
    ao = ao * (.55 + .45 * lisse(-.35, .35, h)); Q = Maille(); Q.ajouter(q, g, n, np.clip(c, 0, 1), ao); return Q

def galet(v, L):
    M = Maille(); c = [lin('#b9b4aa'), lin('#8b8f9a'), lin('#d8c3a4')][v]; boule(M, [(.085, .045, .065), (.07, .05, .075), (.10, .038, .07)][v], (0, .025, 0), np.array([c * .75, c * 1.15]), niv(L, 12, 7, 5), niv(L, 8, 5, 4), ao=(.5, 1), bosse=.08)
    if v == 1 and L == 0: tour(M, [(.0715, -.004), (.0722, .001), (.0715, .006)], lin('#f0ece0'), 14, (0, .027, 0), rz(.5) @ np.diag([1, 1, 1.05]))
    return M
def coquillage(v, L):
    """coquille spiralée à bandes roses et crème"""
    M = Maille(); n = niv(L, 46, 20, 10); t = np.linspace(0, 1, n); a = t * 4.2 * 2 * math.pi; rr = .052 * (1 - t) ** 1.15 + .003; y = .19 * t ** .8; ch = np.c_[np.cos(a) * rr * .75, y, np.sin(a) * rr * .75]; c = lin('#f3d9c0') + (lin('#d9755e') - lin('#f3d9c0')) * (.5 + .5 * np.sin(t * 46))[:, None] * .7; tube(M, ch @ rz(1.35).T + [-.02 + .10, .052, 0], rr * .82 + .004, c, niv(L, 8, 6, 4), ao=.85); boule(M, (.030, .040, .020), (.095, .045, .035), lin('#f7a58c'), 8, 6, .8); return M
def coquille(v, L):
    """coquille en éventail, nervurée"""
    n, m = niv(L, 25, 13, 7), niv(L, 8, 5, 3); P, C, A, F = [], [], [], []
    for i in range(m + 1):
        for k in range(n): s = i / m; a = (k / (n - 1) - .5) * 2.5; r_ = .10 * s * (1 + .05 * math.cos(k * math.pi)); h = .030 * math.sin(s * 2.6 + .25) * math.cos(a * .55) + .0045 * s * math.cos(k * math.pi); P.append((math.sin(a) * r_, h, math.cos(a) * r_ - .05)); C.append(lin('#fff0dc') + (lin('#f08a6c') - lin('#fff0dc')) * (.75 * (.5 + .5 * math.sin(s * 15)) * s)); A.append(.7 + .3 * (k % 2))
    for i in range(m):
        for k in range(n - 1): a = i * n + k; F += [(a, a + n, a + 1), (a + 1, a + n, a + n + 1)]
    M = Maille(); P = np.array(P); nn = normales(P, np.array(F)); nn *= np.sign(nn[:, 1:2] + 1e-6); M.ajouter(P + [0, .004, 0], F, nn, C, A); boite(M, (.045, .014, .02), (0, .01, -.052), col=lin('#f3c0a0')); return M
def etoile(v, L):
    S = Sculpture(); c = [lin('#f0662e'), lin('#d8447a')][v]
    for k in range(5): a = k * 1.2566; d = np.array([math.sin(a), 0, math.cos(a)]); S.cone(d * .012 + [0, .018, 0], d * .098 + [0, .009, 0], .028, .009, c, .018)
    M = S.mailler(.006, niv(L, 700, 220, 70), occl=.1); t = M.tab(); g = (t['p'] * 160).astype(int).sum(1) % 5 == 0; t['c'][:, :3] = np.clip(t['c'][:, :3] * np.where((g & (t['n'][:, 1] > .3))[:, None], 1.9, 1.) + np.where((g & (t['n'][:, 1] > .3))[:, None], .12, 0), 0, 1); Q = Maille(); Q.fusion(t); return Q
def bois_flotte(v, L):
    M = Maille(); r = R(1700 + v); c0, c1 = lin('#a08e78'), lin('#cfc0a8'); q = np.linspace(0, 1, niv(L, 12, 7, 4)); ch = np.c_[(q - .5) * 2.4, .13 + .05 * np.sin(q * 5 + v), .16 * np.sin(q * 3.3 + v)]; tube(M, ch, .13 * (1 - .55 * q) * (1 + .12 * np.sin(q * 17)), c0 + (c1 - c0) * q[:, None], niv(L, 9, 6, 4), ao=.8, bruit=.14)
    for k in range(3): p = ch[int(len(ch) * (.3 + .2 * k))]; d = norm(np.array([.5, .55 + .3 * r.random(), (-1) ** k * .9])); q2 = np.linspace(0, 1, 5)[:, None]; tube(M, p + d * q2 * (.55 - .1 * k) + np.c_[q2 * 0, .10 * q2 ** 2, q2 * 0], .05 * (1 - .75 * q2[:, 0]), c1, niv(L, 6, 5, 3), bruit=.1)
    return M

# ------------------------------------------------------------------ fruits
def feuille_fruit(M, y, c=lin('#5fae3a'), s=1.): q = np.array([[0, 0, 0], [.022, .012, .012], [.05, .006, 0], [.022, .012, -.012]]) * s; M.ajouter(q + [0, y, 0], [(0, 1, 2), (0, 2, 3)], np.array([0, 1., 0]), c); return M
def reflet(M, r, c=(0, 0, 0), a=(.45, .62, .5)): d = norm(a); boule(M, (r * .20, r * .20, r * .05), np.asarray(c) + d * r * .955, (1, 1, 1), 7, 5, R=np.c_[norm(np.cross([0, 1, 0], d)), np.cross(d, norm(np.cross([0, 1, 0], d))), d])
def fruit(nom):
    M = Maille()
    if nom == 'pomme': tour(M, [(.0, -.036), (.018, -.040), (.036, -.026), (.045, .0), (.042, .022), (.028, .036), (.010, .032), (0, .024)], np.array([lin('#c2182a'), lin('#d02030'), lin('#e0303a'), lin('#e83a3c'), lin('#ec4a3c'), lin('#ee6a3a'), lin('#d8903a'), lin('#90602a')]), 14); tube(M, [(0, .025, 0), (.004, .052, 0)], .003, lin('#5a3b22'), 5); feuille_fruit(M, .042); reflet(M, .044)
    if nom == 'orange': boule(M, .043, (0, 0, 0), np.array([lin('#ee7414'), lin('#ffa32a')]), 14, 9); feuille_fruit(M, .042, s=1.1); reflet(M, .043)
    if nom == 'citron': tour(M, [(0, -.054), (.008, -.050), (.022, -.038), (.034, -.014), (.034, .014), (.022, .038), (.008, .049), (0, .052)], np.array([lin('#e0b020')] * 2 + [lin('#f6d32e')] * 4 + [lin('#e6c42c')] * 2), 13); feuille_fruit(M, .046); reflet(M, .035)
    if nom == 'cerise':
        for s in (-1, 1): boule(M, .021, (s * .022, -.03 - .006 * s, 0), np.array([lin('#8c0f22'), lin('#e0263a')]), 10, 7); tube(M, [(s * .022, -.012, 0), (s * .012, .015, 0), (0, .035, 0)], .0018, lin('#6b8a3a'), 4); reflet(M, .021, (s * .022, -.03 - .006 * s, 0))
        feuille_fruit(M, .034)
    if nom == 'baie':
        for k in range(7): a = k * 1.05; p = np.array([math.cos(a) * .017 * (k > 0), .010 * math.sin(k * 2.), math.sin(a) * .017 * (k > 0)]); boule(M, .0135, p, np.array([lin('#2f2a7a'), lin('#6a5ad0')]), 7, 5)
        reflet(M, .0135, (0, .01, 0)); feuille_fruit(M, .018, s=.8)
    return M

ESPECES = dict(feuillu=(feuillu, 3), jungle=(jungle, 3), cerisier=(lambda v, L: fruitier('cerisier', v, L), 2), pommier=(lambda v, L: fruitier('pommier', v, L), 2), oranger=(lambda v, L: fruitier('oranger', v, L), 2), citronnier=(lambda v, L: fruitier('citronnier', v, L), 2), palmier=(palmier, 3), pin=(pin, 3), fougere_arbre=(fougere_arbre, 2), bananier=(bananier, 2), bambou=(bambou, 3), buisson=(buisson, 3), buisson_jungle=(buisson_jungle, 2), buisson_baies=(buisson_baies, 1), fougere=(fougere, 2), fougere_bleue=(lambda v, L: fougere(v + 5, L, (lin('#1f6670'), lin('#7cc4b4')), 5, 10, .85), 1), grandes_feuilles=(grandes_feuilles, 2), herbe=(herbe, 2), herbe_seche=(herbe_seche, 1), hibiscus=(hibiscus, 2), marguerites=(marguerites, 1), lupins=(lupins, 1))
MINERAUX = dict(rocher=(rocher, 4), rocher_mer=(lambda v, L: rocher(v, L, True), 4), galet=(galet, 3), coquillage=(coquillage, 1), coquille=(coquille, 1), etoile=(etoile, 2), bois_flotte=(bois_flotte, 2))
if __name__ == '__main__':
    E = Export()
    for nom, (f, n) in ESPECES.items():
        ch = []
        for v in range(n):
            for L in range(3): M = f(v, L); ch.append(M.nb()); E.objet(f'{nom}_{v}_L{L}', {'plante': M})
        print(nom, ch)
    json.dump(ancres, open(os.path.join(SORTIE, '..', 'monde', 'ancres.json'), 'w'), separators=(',', ':')); E.ecrire('vegetation')
    E = Export()
    for nom, (f, n) in MINERAUX.items():
        ch = []
        for v in range(n):
            for L in range(3): M = f(v, L); ch.append(M.nb()); E.objet(f'{nom}_{v}_L{L}', {'pierre' if 'rocher' in nom else 'uni': M})
        print(nom, ch)
    for f in ('pomme', 'orange', 'citron', 'cerise', 'baie'): E.objet(f, {'uni': fruit(f)})
    E.ecrire('mineraux')
