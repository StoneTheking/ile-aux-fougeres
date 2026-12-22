"""Caramel, oiseaux, papillons, poissons et jardin sous-marin. Les poissons nagent vers +z."""
from charpente import *
R_ = np.random.default_rng(5)
def loft(M, prof, col, n=14, ferme=True, pli=None):
    """prof : (z, y centre, demi-largeur, demi-hauteur) ; col(z, angle, y relatif) ; angle 0 = dos"""
    P, F, C = [], [], []; prof = np.array(prof, float)
    for z, cy, w, h in prof:
        for i in range(n):
            a = i / n * 2 * math.pi; s, c = math.sin(a), math.cos(a); x, y = w * np.sign(s) * abs(s) ** .9, h * np.sign(c) * abs(c) ** .95; P.append((x, cy + y, z)); C.append(col(z, a, c))
    m = len(prof)
    for i in range(m - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; F += [(a, a + n, b), (b, a + n, b + n)]
    P = np.array(P); F = np.array(F); c0 = np.repeat(np.c_[np.zeros(m), prof[:, 1], prof[:, 0]], n, 0); nn = normales(P, F); inv = np.einsum('ij,ij->i', nn, P - c0).sum() < 0
    if inv: F = F[:, ::-1]; nn = -nn
    M.ajouter(P, F, nn, np.array(C)); return M
def nageoire(M, pts, col, axe='x', ep=.0, double=True):
    """feuille plate : liste de points du contour, éventail depuis le premier"""
    P = np.array(pts, float); c = np.asarray(col, float); F = [(0, i, i + 1) for i in range(1, len(P) - 1)]; n = norm(np.cross(P[1] - P[0], P[-1] - P[0])); C = np.tile(c, (len(P), 1)) if c.ndim == 1 else c; M.ajouter(P, F, np.tile(n, (len(P), 1)), C); M.ajouter(P, [f[::-1] for f in F], np.tile(-n, (len(P), 1)), C); return M
def yeux(M, x, y, z, r, iris=lin('#f2e6b8')):
    for s in (-1, 1): boule(M, (r * .55, r, r), (s * x, y, z), iris, 8, 6); boule(M, (r * .45, r * .55, r * .55), (s * (x + r * .22), y, z + r * .12), lin('#0d0d10'), 7, 5)
def poisson(L, H, W, col, queue, dors, ventre, pect, cq, cd, oeil=(.72, .20, .055), forme=None, n=14, k=22):
    M = Maille(); z = np.linspace(-1, 1, k); f = forme or (lambda t: math.sin(math.pi * min(1, (t + 1) / 2 * .93 + .07)) ** .72)
    pr = [(q * L * .5, 0, max(W * .5 * f(q) ** 1.0, .003 * L), max(H * .5 * f(q), .010 * L if q > .9 else .05 * H)) for q in z]; loft(M, pr, lambda zz, a, c: col(zz / (L * .5), a, c), n)
    if queue: a, o = queue; nageoire(M, [(0, 0, -L * .47), (0, H * a * .5, -L * (.5 + o)), (0, H * a * .28, -L * (.5 + o * .62)), (0, 0, -L * (.5 + o * .45)), (0, -H * a * .28, -L * (.5 + o * .62)), (0, -H * a * .5, -L * (.5 + o))], cq)
    for (z0, z1, h, s) in dors + ventre:
        sg = 1 if (z0, z1, h, s) in dors else -1; y = lambda q: sg * H * .5 * f(q) * .94; m = 6; pts = [(0, y(z1), z1 * L * .5)] + [(0, y(z1 + (z0 - z1) * i / m) + sg * h * H * math.sin(math.pi * min(1, .16 + i / m * .80)) ** .7, (z1 + (z0 - z1) * i / m - s * i / m) * L * .5) for i in range(m + 1)] + [(0, y(z0), z0 * L * .5)]; nageoire(M, pts, cd)
    zz, yy, l, h = pect
    for s in (-1, 1): x = W * .5 * f(zz) * .92; nageoire(M, [(s * x, yy * H, zz * L * .5), (s * (x + l * .55), yy * H + h * .35, zz * L * .5 - l * .45), (s * (x + l * .62), yy * H - h * .25, zz * L * .5 - l * .85), (s * (x + l * .25), yy * H - h * .5, zz * L * .5 - l * .55)], cd)
    ze, ye, r = oeil; yeux(M, W * .5 * f(ze) * .86, ye * H, ze * L * .5, r * L); return M
B2 = lambda a, b, t: np.asarray(a) * (1 - t) + np.asarray(b) * t
def sardine(): c1, c2 = lin('#2f5f86'), lin('#d5e2e6'); return poisson(.26, .060, .034, lambda z, a, c: B2(c2, c1, lisse(.05, .5, c)) * (1 - .35 * (abs(c - .25) < .12 and (int((z + 1) * 9) % 2 == 0))), (1.5, .16), [(-.05, .25, .32, .1)], [(-.6, -.35, .2, .1)], (.55, -.12, .035, .02), lin('#6f93a8'), lin('#7fa3b5'), (.78, .10, .030))
def chirurgien():
    bl, no, ja = lin('#2b62c4'), lin('#141a36'), lin('#f0bf2e'); f = lambda t: (max(0, 1 - abs((t - .10) / .98) ** 2.6)) ** .62 * (1 if t > -.6 else lisse(-1.05, -.55, t) * .8 + .2)
    return poisson(.34, .20, .058, lambda z, a, c: ja if z < -.80 else no if (abs(z + .15) < .52 and c > .12 and not ((z + .12) / .30) ** 2 + ((c - .42) / .22) ** 2 < 1) else bl * (.85 + .3 * c), (.95, .18), [(-.72, .52, .17, .06)], [(-.72, .15, .15, .06)], (.42, -.10, .075, .05), ja, bl * .75, (.74, .16, .036), f, 16, 26)
def dore(): o, y = lin('#e08a2a'), lin('#f6cf5a'); return poisson(.42, .150, .076, lambda z, a, c: B2(y, o, lisse(-.3, .7, c)) * (.88 + .16 * math.cos(z * 40) * (abs(c) < .7)), (1.25, .17), [(-.55, .48, .24, .12)], [(-.62, -.2, .20, .1)], (.45, -.12, .07, .045), o * 1.05, lin('#f3a63a'), (.74, .16, .034))
def clown():
    o, w, n_ = lin('#ee6a1f'), lin('#f7f2e6'), lin('#1a1413')
    def col(z, a, c):
        for zc, l in ((.50, .13), (-.05, .15), (-.70, .10)):
            d = abs(z - zc - (.08 * (1 - abs(c)) if zc < .2 and zc > -.3 else 0)); 
            if d < l: return w
            if d < l + .055: return n_
        return o * (.9 + .15 * c)
    return poisson(.16, .074, .040, col, (1.05, .15), [(-.62, .42, .22, .05)], [(-.62, -.2, .20, .05)], (.40, -.10, .034, .03), lin('#ee7a26'), lin('#e8651d'), (.76, .14, .042), n=14, k=34)
def bar(): d, v = lin('#5d6f63'), lin('#e2ded0'); return poisson(.66, .155, .092, lambda z, a, c: B2(v, d, lisse(-.15, .55, c)) * (.90 + .16 * (math.sin(z * 34 + c * 3) > .3) * (c > -.2)), (1.35, .15), [(-.08, .34, .28, .1), (-.55, -.18, .22, .1)], [(-.62, -.32, .22, .1)], (.48, -.12, .085, .05), lin('#7b8a7a'), lin('#8b9a86'), (.80, .14, .026))
def lune(): b, w = lin('#e9c84c'), lin('#f5efd8'); f = lambda t: max(0, 1 - abs(t) ** 2.3) ** .55; return poisson(.40, .37, .058, lambda z, a, c: lin('#1f2430') if abs(z - .62) < .085 or abs(z + .10) < .06 + .02 * c else B2(w, b, lisse(-.2, .9, c * .5 + .5 - z * .3)), (.50, .16), [(-.80, .15, .20, .5)], [(-.80, .15, .20, .5)], (.40, -.10, .06, .05), b, b * 1.05, (.66, .10, .034), f, 18, 30)
def merou(): a_, b = lin('#7a4c36'), lin('#c9a27a'); return poisson(1.05, .42, .27, lambda z, a, c: B2(b, a_, lisse(-.6, .4, c + .5 * (bruit3(np.array([z * 7, math.sin(a) * 2.4, c * 2.4])) - .5) * 2.4)) * (.85 + .3 * bruit3(np.array([z * 15, a * 3, 1.]))), (.80, .13), [(-.72, .35, .15, .05)], [(-.68, -.25, .14, .05)], (.38, -.10, .17, .13), a_ * .9, a_ * 1.05, (.74, .20, .024), lambda t: (max(0, 1 - abs((t - .12) / 1.06) ** 2.3)) ** .55 * (1 - .92 * lisse(.62, 1.02, t) ** 1.5) * (1 if t > -.4 else lisse(-1.25, -.3, t)), 18, 26)
def requin():
    M = Maille(); d, v = lin('#5c7786'), lin('#dfe5e2'); L = 2.5; f = lambda t: (max(0, 1 - ((t - .16) / .86) ** 2)) ** .62 if t > .16 else (.10 + .90 * lisse(-1.02, .16, t)); pr = [(t * L / 2, .02 * (t > .5) - .03 * lisse(.6, 1., t), .215 * f(t) + .004, .235 * f(t) + .004) for t in np.linspace(-1, 1.012, 30)]; loft(M, pr, lambda z, a, c: B2(v, d, lisse(-.28, -.02, c)) * (.92 + .12 * bruit3(np.array([z * 4, a * 2, 0]))), 18)
    na = lambda p, c=d: nageoire(M, p, c); na([(0, .20, .30), (0, .56, -.16), (0, .52, -.24), (0, .36, -.20), (0, .19, -.18)]); na([(0, .10, -.82), (0, .19, -.98), (0, .09, -.98)]); na([(0, 0, -1.16), (0, .52, -1.62), (0, .46, -1.66), (0, .10, -1.38), (0, -.10, -1.36), (0, -.28, -1.46), (0, -.05, -1.18)])
    for s in (-1, 1): na([(s * .17, -.09, .42), (s * .70, -.26, -.02), (s * .66, -.26, -.10), (s * .40, -.19, .08), (s * .15, -.10, .12)], d * .95); na([(s * .06, -.09, -.55), (s * .20, -.17, -.76), (s * .06, -.10, -.72)]); [boite(M, (.004, .11, .010), (s * .204 * (1 - .05 * k), .0, .56 + .05 * k), ry(s * .25), d * .45, b=.001) for k in range(4)]
    yeux(M, .125, .045, .98, .026, lin('#20262a')); tube(M, [(-.11, -.095, .90), (-.06, -.12, 1.00), (0, -.125, 1.04), (.06, -.12, 1.00), (.11, -.095, .90)], .008, d * .4, 5); return M

# ------------------------------------------------------------------ oiseaux et papillon
def aile(M, st, haut, bas, n=6):
    """st : (x, bord d'attaque z, bord de fuite z, y, épaisseur, couleur haut)"""
    P, N_, C, F = [], [], [], []
    for x, z0, z1, y, e, c in st:
        for i in range(n): t = i / (n - 1); P.append((x, y + e * math.sin(math.pi * min(1, t * .9 + .08)) ** .7, z0 + (z1 - z0) * t)); C.append(np.asarray(c) * (1 - .18 * (t > .7)))
        for i in range(n): t = i / (n - 1); P.append((x, y - e * .25, z0 + (z1 - z0) * t)); C.append(np.asarray(bas) * (1 - .15 * (t > .7)))
    m = len(st)
    for i in range(m - 1):
        for j in range(n - 1):
            for f in (0, 1): a = i * 2 * n + f * n + j; b = a + 2 * n; F += [(a, a + 1, b), (a + 1, b + 1, b)] if not f else [(a, b, a + 1), (a + 1, b, b + 1)]
    P = np.array(P); F = np.array(F); s = np.cross(P[F[0][1]] - P[F[0][0]], P[F[0][2]] - P[F[0][0]])[1]; F = F if s > 0 else F[:, ::-1]; M.ajouter(P, F, normales(P, F), np.array(C)); return M
def mouette():
    w, g, no = lin('#f4f2ea'), lin('#a9b6bf'), lin('#23262b'); S = Sculpture(); S.oeuf((0, 0, 0), (.088, .080, .21), w, .02).oeuf((0, .040, .175), (.056, .054, .070), w, .03).cone((0, .004, -.15), (0, .012, -.31), .050, .020, w, .03).oeuf((0, .035, -.05), (.080, .055, .16), g, .02); M = S.mailler(.012, 900, None, 1, 0); jo = lin('#eeb034'); tube(M, [(0, .036, .225), (0, .031, .262), (0, .018, .285)], [.014, .011, .004], jo, 7); yeux(M, .042, .056, .200, .0085, no); nageoire(M, [(0, .012, -.28), (.07, .012, -.40), (0, .014, -.42), (-.07, .012, -.40)], w)
    for s in (-1, 1): tube(M, [(s * .03, -.06, -.06), (s * .03, -.075, -.20)], .007, jo, 5)
    I, X = Maille(), Maille(); aile(I, [(0, .10, -.10, 0, .018, g), (.10, .115, -.11, .008, .016, g), (.24, .13, -.085, .012, .012, g), (.34, .125, -.07, .010, .010, g)], g, w); aile(X, [(0, .125, -.07, 0, .010, g), (.14, .085, -.085, -.004, .008, g), (.26, .02, -.11, -.010, .006, g), (.34, -.035, -.125, -.014, .005, no), (.42, -.10, -.145, -.02, .003, no)], g, w); return M, I, X
def oiseau():
    c = lin('#2c2a33'); M = Maille(); loft(M, [(-.24, 0, .004, .004), (-.16, 0, .028, .012), (-.06, 0, .045, .040), (.06, 0, .045, .042), (.14, .006, .028, .030), (.19, .004, .010, .010), (.23, 0, .002, .002)], lambda z, a, k: c * (1 + .3 * (k < 0)), 8); nageoire(M, [(0, 0, -.14), (.06, 0, -.29), (0, 0, -.26), (-.06, 0, -.29)], c)
    for s in (-1, 1): nageoire(M, [(s * .02, .015, .08), (s * .22, .02, .11), (s * .50, .02, -.02), (s * .46, .02, -.06), (s * .24, .015, -.06), (s * .02, .01, -.08)], c)
    return M
def papillon():
    M = Maille(); tube(M, [(0, 0, -.018), (0, 0, .014)], .0022, lin('#2a211c'), 5); [tube(M, [(0, 0, .013), (s * .006, .006, .026)], .0005, lin('#2a211c'), 4) for s in (-1, 1)]
    for s in (-1, 1):
        for pts in ([(0, .001, .010), (.010, .001, .026), (.030, .001, .034), (.036, .001, .026), (.032, .001, .010), (.014, .001, .0)], [(0, .001, .002), (.014, .001, .0), (.028, .001, -.004), (.030, .001, -.018), (.020, .001, -.030), (.008, .001, -.024), (0, .001, -.008)]):
            P = np.array(pts) * [s, 1, 1]; c0 = P.mean(0); ext = np.tile(lin('#241c1c'), (len(P), 1)); V = np.vstack([[c0], c0 + (P - c0) * .72, P]); n = len(P); C = np.vstack([[[1, 1, 1]], np.ones((n, 3)) * .92, ext]); F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [t for i in range(n) for t in ((1 + i, 1 + n + i, 1 + (i + 1) % n), (1 + (i + 1) % n, 1 + n + i, 1 + n + (i + 1) % n))]; M.ajouter(V, F, np.tile([0, 1., 0], (len(V), 1)), C)
    return M
def flamant():
    ro, rc, no = lin('#ee7f86'), lin('#f5a9a4'), lin('#26201f'); S = Sculpture(); S.oeuf((0, 1.02, 0), (.13, .125, .22), rc, .02, rx(.25)).oeuf((0, 1.035, -.10), (.115, .10, .20), ro, .03, rx(.35)).cone((0, 1.05, .16), (0, 1.10, .24), .065, .042, rc, .05); M = S.mailler(.017, 1100, lambda G: .004 * np.sin(G[..., 2] * 60 + G[..., 1] * 30), 1, .2); [nageoire(M, [(s * .05, 1.05, -.2), (s * .07, .98, -.36), (s * .02, .95, -.38), (0, 1.0, -.22)], no) for s in (-1, 1)]
    J = Maille()
    for s in (-1, 1): z = .02 if s > 0 else -.03; tube(J, [(s * .05, .94, z), (s * .048, .52, z - .03)], [.017, .011], ro, 7); boule(J, .019, (s * .048, .52, z - .03), ro * .9, 8, 6); tube(J, [(s * .048, .52, z - .03), (s * .05, .02, z + .01)], [.011, .009], ro, 7); [tube(J, [(s * .05, .015, z + .01), (s * .05 + q * .045, .006, z + .085)], [.009, .005], ro * .9, 5) for q in (-1, 0, 1)]
    # cou en S, objets séparés pour qu'il puisse plonger
    C = Maille(); ch = np.array([[0, 0, 0], [0, .06, .10], [0, .18, .15], [0, .31, .11], [0, .43, .05], [0, .55, .05], [0, .635, .115]]); t = np.linspace(0, 6, 22); p = np.stack([np.interp(t, range(7), ch[:, i]) for i in range(3)], 1); p = np.vstack([p[:1], (p[:-2] + p[1:-1] * 2 + p[2:]) / 4, p[-1:]]); tube(C, p, np.linspace(.040, .024, 22), rc, 9); T = Sculpture(); T.oeuf((0, .645, .140), (.037, .040, .058), rc, .01).cone((0, .635, .185), (0, .600, .235), .021, .017, lin('#f6e3d2'), .01).cone((0, .600, .235), (0, .555, .250), .017, .008, no, .006); C.fusion(T.mailler(.007, 700, None, 1, 0)); yeux(C, .032, .655, .158, .0075, lin('#f5d64a')); return M, J, C

# ------------------------------------------------------------------ Caramel
def caramel():
    v, v2, ec, ec2, bo = lin('#7f9a4e'), lin('#a9bd6e'), lin('#b46f34'), lin('#7a4526'), lin('#e4b966'); S = Sculpture()
    S.oeuf((0, .245, 0), (.330, .110, .400), bo, .03).oeuf((0, .300, -.010), (.315, .235, .375), ec, .015).pave((0, .06, 0), (.9, .20, 1.1), .001, None, .03, ID, '-').oeuf((0, .195, .02), (.250, .075, .335), lin('#f0dca8'), .02).cone((0, .27, .27), (0, .34, .40), .105, .085, v, .05).cone((0, .19, -.34), (0, .16, -.50), .050, .012, v, .03)
    M = S.mailler(.0135, 7600, lambda G: 0 * G[..., 0], 1, .4); t = M.tab(); p = t['p']; d = (p - [0, .27, -.01]) / [.32, .24, .38]; haut = (p[:, 1] > .285) & (np.linalg.norm(d * [1, 1, 1], axis=1) > .80) & (p[:, 2] < .33)
    ctr = [(0, 1, .52), (0, 1, 0), (0, 1, -.52)] + [(s * .80, .55, z) for s in (-1, 1) for z in (.60, .20, -.20, -.60)] + [(0, .5, .95), (0, .5, -.95)]; ctr = norm(np.array(ctr)); dn = norm(d); q = np.arccos(np.clip(dn @ ctr.T, -1, 1)); o = np.sort(q, 1); bord = o[:, 1] - o[:, 0]; k = np.argmin(q, 1); tein = np.array([.9, 1.06, .94, 1.08, .96, 1.02, .92, 1.1, .97, 1.04, .9, 1., 1.03])[k % 13]; anneau = .5 + .5 * np.sin(o[:, 0] * 46); c = B2(ec2 * .55, B2(ec * 1.25, ec, .5), lisse(.02, .085, bord)[:, None]) * tein[:, None] * (.88 + .16 * anneau[:, None]); c = c + bo * .35 * lisse(.22, .0, o[:, 0])[:, None]; t['c'][haut, :3] = c[haut]
    relief = np.where(haut, (lisse(0, .10, bord) - .5) * .016, 0); t['p'] = p + t['n'] * relief[:, None]; t['n'] = normales(t['p'], t['f']); C = Maille(); C.fusion(t)
    for i in range(18):  # bord de carapace
        a = (i + .5) / 18 * 2 * math.pi; 
        if abs(math.atan2(math.sin(a - math.pi / 2), math.cos(a - math.pi / 2))) < .30: continue
        boule(C, (.062, .030, .034), (math.cos(a) * .325, .262, math.sin(a) * .392 - .005), bo * (.85 + .25 * (i % 2)), 9, 6, R=ry(math.pi / 2 - a) @ rx(.35))
    # tête
    T = Sculpture(); T.cone((0, -.03, -.06), (0, .055, .085), .078, .076, v, .04).oeuf((0, .100, .165), (.118, .108, .128), v, .05).oeuf((0, .062, .235), (.094, .066, .082), v2, .04).oeuf((0, .052, .205), (.088, .052, .095), v2, .03)
    [T.oeuf((s * .064, .062, .200), (.040, .032, .044), lin('#d8936a'), .03) for s in (-1, 1)]
    T.libre(lambda q_: np.maximum(np.abs(q_[..., 1] - .050 - 3.2 * q_[..., 0] ** 2) - .0028, .185 - q_[..., 2]), (-.085, .03, .18), (.085, .085, .34), None, .004, '-'); [T.oeuf((s * .016, .088, .314), (.005, .004, .007), None, .003, op='-') for s in (-1, 1)]
    th = T.mailler(.0070, 5200, None, 1, .10); tt = th.tab(); tp = tt['p']; bm = (np.abs(tp[:, 1] - .050 - 3.2 * tp[:, 0] ** 2) < .0045) & (tp[:, 2] > .20) & (np.abs(tp[:, 0]) < .082); tt['c'][bm, :3] *= .45; H = Maille(); H.fusion(tt); Y = Maille()
    for s in (-1, 1):
        o = np.array([s * .060, .128, .238]); boule(Y, (.031, .036, .028), o, lin('#fbf7ea'), 16, 12); d_ = norm(np.array([s * .22, -.02, 1.])); Rb = base(d_)
        for r, h, cc in ((.0225, .0205, lin('#5a3417')), (.0205, .0220, lin('#8a5526')), (.0135, .0235, lin('#120d0b'))): tour(Y, [(r, h), (r * .6, h + .0030), (0, h + .0040)], cc, 16, o, Rb)
        boule(Y, .0062, o + d_ * .0265 + [.007, .010, 0], (1, 1, 1), 8, 6); boule(Y, .0030, o + d_ * .0275 + [-.006, -.007, 0], (1, 1, 1), 6, 4)
    pa = Maille(); [pa.fusion(_paup(s, v)) for s in (-1, 1)]
    K = Sculpture(); cu = lin('#7a4a2b'); K.oeuf((0, .118, .140), (.130, .116, .128), cu, .01).pave((0, .02, .30), (.4, .32, .20), .02, None, .012, rx(-.35), '-').pave((0, -.02, .1), (.4, .11, .5), .001, None, .01, ID, '-'); [K.oeuf((s * .122, .050, .135), (.022, .060, .044), cu * .9, .012) for s in (-1, 1)]; K.anneau((0, .128, .140), .1225, .011, cu * 1.5, .004, rx(-.95), ovale=1.02); ca = K.mailler(.0072, 2600, plis_(.0016), 1, .15)
    J = Maille(); [tube(J, [(s * .118, .020, .150), (s * .075, -.045, .165), (0, -.066, .172)], .0085, cu * .75, 6) for s in (-1, 1)]; boule(J, .013, (.040, -.056, .178), LAITON, 8, 6)
    # lunettes d'aviateur (glissent du front aux yeux)
    L, V, G_ = Maille(), Maille(), Maille(); [tour(L, [(.046, -.016), (.050, -.012), (.050, .014), (.045, .020), (.040, .020), (.040, .004)], LAITON, 20, (s * .058, 0, .0), ry(s * .22) @ rx(math.pi / 2)) for s in (-1, 1)]; [tour(V, [(.041, .012), (.02, .017), (0, .018)], lin('#6fc6cf'), 18, (s * .058, 0, 0), ry(s * .22) @ rx(math.pi / 2)) for s in (-1, 1)]; tube(L, [(-.014, .004, .012), (.014, .004, .012)], .006, LAITON, 6); tube(G_, [(s_ * .148 * math.sin(a) , -.002, -.118 + .118 * math.cos(a)) for s_ in (1,) for a in np.linspace(.62, 2 * math.pi - .62, 24)], .011, lin('#3a2619'), 6, aplat=None)
    # pattes
    def patte(av, s):
        Q = Sculpture(); Q.cone((0, .02, 0), (s * .055, -.085, .045 * av), .078, .064, v, .03).cone((s * .055, -.085, .045 * av), (s * .060, -.165, .055 * av), .064, .072, v, .03).pave((0, -.31, 0), (.5, .20, .5), .001, None, .01, ID, '-'); m_ = Q.mailler(.0115, 900, None, 1, .2); tt_ = m_.tab(); g = bruit3(tt_['p'] * 38) > .62; tt_['c'][g, :3] = tt_['c'][g, :3] * .6 + v2 * .4; m2 = Maille(); m2.fusion(tt_); [boule(m2, (.013, .012, .020), (s * .060 + q * .033, -.200, .055 * av + .066), lin('#f2e6c4'), 7, 5) for q in (-1, 0, 1)]; return m2
    # écharpe rouge
    Ec = Sculpture(); r_ = lin('#c93a2e'); Ec.anneau((0, .335, .385), .098, .034, r_, .01, rx(.95)).anneau((0, .350, .360), .102, .026, r_ * 1.2, .01, rx(1.05) @ rz(.1)); en = Ec.mailler(.0105, 1500, plis_(.004, 40), 1, .2); pans = []
    for k in range(2):
        P, F, C_ = [], [], []; n = 12
        for i in range(n + 1): t_ = i / n; w = .042 + .020 * t_; [P.append((u * w, 0, -.44 * t_)) or C_.append(r_ * (.85 + .3 * ((i // 2) % 2)) if i < n - 1 else lin('#f0d9a4')) for u in (-1, -.33, .33, 1)]
        for i in range(n):
            for j in range(3): a = i * 4 + j; F += [(a, a + 1, a + 4), (a + 1, a + 5, a + 4)]
        m_ = Maille(); m_.ajouter(P, F, np.tile([0, 1., 0], (len(P), 1)), np.array(C_)); pans.append(m_)
    return dict(corps={'uni': C}, tete={'uni': H, 'yeux': Y}, casquec={'tissu': ca, 'metal': J}, lunettes={'metal': L, 'verrec': V, 'tissu': G_}, paupc={'uni': pa}, ech={'tissu': en}, pan0={'tissu': pans[0]}, pan1={'tissu': pans[1]}, pattes=[(n, patte(av, s), pos) for n, av, s, pos in (('avG', 1, 1, (.225, .205, .235)), ('avD', 1, -1, (-.225, .205, .235)), ('arG', -.3, 1, (.215, .200, -.225)), ('arD', -.3, -1, (-.215, .200, -.225)))])
def _paup(s, v):
    M = Maille(); o = np.array([s * .060, .128, .238]); P, F = [], []
    for i in range(6):
        b = i / 5 * 1.9 + 1.45
        for k in range(11): a = k / 10 * math.pi; P.append(o + np.array([.0335 * math.cos(a), .0385 * math.sin(a) * math.sin(b), .0305 * math.sin(a) * -math.cos(b)]))
    for i in range(5):
        for k in range(10): a = i * 11 + k; F += [(a, a + 1, a + 11), (a + 1, a + 12, a + 11)]
    P = np.array(P); M.ajouter(P, F, norm(P - o), v * 1.05); return M
def plis_(a=.004, f=26.): return lambda G: a * (np.sin(G[..., 1] * f + 9 * fbm3(G * 9, 2)) * .5 + (fbm3(G * 16, 2) - .5) * 1.6)

# ------------------------------------------------------------------ jardin sous-marin (uv.x : souplesse, uv.y : phase)
def souple(M, k=1., H=1.):
    t = M.tab(); h = np.clip(t['p'][:, 1] / H, 0, 1); t['u'] = np.c_[h * k, bruit3(t['p'] * 3)]; m = Maille(); m.ajouter(t['p'], t['f'], t['n'], t['c'][:, :3], t['c'][:, 3], t['u']); return m
def algue(g):
    r = np.random.default_rng(g); M = Maille()
    for b in range(5 if g else 6):
        a0 = r.random() * 6.28; ro = .10 + .20 * r.random(); x0, z0 = math.cos(a0) * ro, math.sin(a0) * ro; H = (2.2 + 1.8 * r.random()) * (1 if g == 0 else .62); n = 9; w = .10 + .05 * r.random(); c0, c1 = lin('#2f5f3a'), lin('#9fb04a'); P, F, C = [], [], []; cap = r.random() * 6.28
        for i in range(n + 1): t = i / n; ww = w * math.sin(math.pi * min(1, t * .86 + .10)) ** .6 * (1 + .25 * math.sin(i * 2.1 + b)); an = cap + t * 2.2; [P.append((x0 + math.cos(an) * ww * u + .22 * t * t * math.cos(a0), H * t, z0 + math.sin(an) * ww * u + .22 * t * t * math.sin(a0))) or C.append(B2(c0, c1, t ** 1.3) * (1.12 if u == 0 else .92)) for u in (-1, 0, 1)]
        for i in range(n):
            for j in range(2): a = i * 3 + j; F += [(a, a + 1, a + 3), (a + 1, a + 4, a + 3)]
        M.ajouter(P, F, None, np.array(C))
    return souple(M, 1., 3.5)
def corail(col, g):
    r = np.random.default_rng(g); S = Sculpture()
    def br(p, d, L, ra, n):
        q = p + d * L; c = B2(col * .75, np.clip(col * 1.35 + .08, 0, 1), min(1, q[1] / .62)); S.cone(p, q, ra, ra * .74, c, .02)
        if n == 0: S.oeuf(q, ra * .95, np.clip(col * 1.5 + .15, 0, 1), .01); return
        for k in range(2 if r.random() < .55 else 3): e = norm(d + r.normal(size=3) * [.75, .30, .75] + [0, .22, 0]); br(q, e, L * (.70 + .25 * r.random()), ra * .76, n - 1)
    for k in range(4): a = k * 1.57 + r.random(); br(np.array([math.cos(a) * .06, 0, math.sin(a) * .06]), norm(np.array([math.cos(a) * .7, 1., math.sin(a) * .7])), .17, .042, 3)
    return S.mailler(.017, 2600, None, 0, .3)
def cerveau():
    S = Sculpture(); c = lin('#cf9a6a'); S.oeuf((0, .10, 0), (.42, .33, .40), c, .05).pave((0, -.25, 0), (1.5, .5, 1.5), .001, None, .01, ID, '-')
    def b(G): q = G * 5.2; d = q + 1.7 * np.stack([fbm3(q * .55 + 3, 2), fbm3(q * .55 + 9, 2), fbm3(q * .55 + 21, 2)], -1); return -.020 * np.abs(np.sin(d[..., 0] * 2.6 + d[..., 1] * 1.9) * .6 + np.sin(d[..., 2] * 2.7 - d[..., 1] * 1.6) * .6)
    M = S.mailler(.0165, 5200, b, 0, .10); t = M.tab(); q = np.linalg.norm((t['p'] - [0, .10, 0]) / [.42, .33, .40], axis=1); t['c'][:, :3] *= (.55 + .85 * lisse(1.0, 1.065, q))[:, None]; m = Maille(); m.fusion(t); return m
def gorgone():
    r = np.random.default_rng(3); M = Maille(); c = lin('#8a4bb0')
    def br(p, a, L, ra, n):
        q = p + np.array([math.sin(a) * L, math.cos(a) * L, .02 * r.normal()]); tube(M, [p, (p + q) / 2 + [0, 0, .01 * r.normal()], q], [ra, ra * .9, ra * .8], np.clip(c * (.7 + .5 * q[1]) + .03 * (n == 0), 0, 1), 5 if n > 1 else 4)
        if n: [br(q, a + s * (.30 + .25 * r.random()), L * (.78 + .15 * r.random()), ra * .74, n - 1) for s in (-1, 1)]
    br(np.array([0, 0, 0.]), 0, .24, .026, 5); return souple(M, .35, 1.2)
def eponge():
    M = Maille(); r = np.random.default_rng(6); c = lin('#e5bd35')
    for k in range(7): a = k * .9 + r.random() * .4; ro = .06 + .14 * (k > 1) * r.random() + .05; h = .35 + .45 * r.random(); ra = .055 + .025 * r.random(); d = norm(np.array([math.cos(a) * .22, 1, math.sin(a) * .22])); tour(M, [(ra * .8, 0), (ra * .9, h * .3), (ra * 1.05, h * .7), (ra * 1.18, h * .96), (ra * 1.10, h), (ra * .82, h * .97), (ra * .70, h * .7), (0, h * .55)], [c * .55, c * .8, c, c * 1.15, c * 1.25, c * .9, c * .35, c * .15], 12, (math.cos(a) * ro, 0, math.sin(a) * ro), base(d))
    return M
def anemone():
    M = Maille(); r = np.random.default_rng(9); c, b = lin('#e58ab0'), lin('#a95078'); tour(M, [(.20, -.02), (.17, .08), (.20, .15), (.12, .17), (0, .16)], [b * .7, b, b * 1.1, b * 1.2, b], 18)
    for k in range(64): a = k * 2.39996; q = math.sqrt((k + .5) / 64); x, z = math.cos(a) * q * .19, math.sin(a) * q * .19; h = .20 + .07 * r.random(); o = .30 + .75 * q; t = np.linspace(0, 1, 5)[:, None]; d = np.array([math.cos(a), 0, math.sin(a)]); p = np.array([x, .14, z]) + d * (t * h * o * .7) + np.array([0, 1, 0]) * (h * t * (1 - .35 * o * t)); tube(M, p, [.013, .0125, .012, .0125, .014], np.clip(np.vstack([c * .7, c * .85, c, c * 1.15, lin('#ffe1ec')]) , 0, 1)[2] * (.8 + .3 * r.random()), 5); boule(M, .0165, p[-1], lin('#fbd3e2'), 6, 5)
    return souple(M, .28, .4)
def posidonie():
    M = Maille(); r = np.random.default_rng(12)
    for k in range(26):
        a, ro = r.random() * 6.28, .42 * math.sqrt(r.random()); x, z = math.cos(a) * ro, math.sin(a) * ro; h = .35 + .4 * r.random(); w = .013; cp = r.random() * 6.28; bx, bz = .18 * r.normal(), .18 * r.normal(); P, C, F = [], [], []
        for i in range(5): t = i / 4; ww = w * (1 - .75 * t ** 3); [P.append((x + bx * t * t + s * math.cos(cp) * ww, h * t, z + bz * t * t + s * math.sin(cp) * ww)) or C.append(B2(lin('#24553c'), lin('#8fb55a'), t)) for s in (-1, 1)]
        for i in range(4): F += [(i * 2, i * 2 + 1, i * 2 + 2), (i * 2 + 1, i * 2 + 3, i * 2 + 2)]
        M.ajouter(P, F, np.tile(norm(np.array([math.sin(cp), .6, -math.cos(cp)])), (10, 1)), np.array(C))
    return souple(M, .5, .75)

if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    F_ = dict(sardine=sardine, chirurgien=chirurgien, dore=dore, clown=clown, bar=bar, lune=lune, merou=merou, requin=requin, mouette=mouette, oiseau=oiseau, papillon=papillon, flamant=flamant, caramel=caramel, algue_0=lambda: algue(0), algue_1=lambda: algue(1), corail_0=lambda: corail(lin('#e2574a'), 1), corail_1=lambda: corail(lin('#ee8a35'), 2), cerveau=cerveau, gorgone=gorgone, eponge=eponge, anemone=anemone, posidonie=posidonie)
    def fab(n): return F_[n]()
    with ProcessPoolExecutor(4, mp_context=mp.get_context('fork')) as ex: r = dict(zip(F_, ex.map(fab, F_)))
    E = Export()
    for n in list(F_)[:8] + ['oiseau', 'papillon']: E.objet(n, {'uni': r[n]})
    c, i, x = r['mouette']; E.objet('mouette', {'uni': c}); E.objet('mouette_aile', {'uni': i}); E.objet('mouette_bout', {'uni': x}); c, j, k = r['flamant']; E.objet('flamant', {'uni': c}); E.objet('flamant_pattes', {'uni': j}); E.objet('flamant_cou', {'uni': k}); E.ecrire('faune')
    E = Export(); C = r['caramel']; ra = E.repere('caramel'); E.objet('corps', C['corps'], parent=ra); te = E.objet('tete', C['tete'], (0, .355, .385), ra); E.objet('casquec', C['casquec'], parent=te); E.objet('lunettes', C['lunettes'], (0, .208, .218), te); pq = C['paupc']['uni'].tab(); pq['p'] = pq['p'] - [0, .128, .238]; E.objet('paupc', {'uni': pq}, (0, .128, .238), te); E.objet('ech', C['ech'], parent=ra); E.objet('pan0', C['pan0'], (.075, .345, .325), ra); E.objet('pan1', C['pan1'], (-.02, .385, .300), ra); [E.objet('patte_' + n, {'uni': m}, p, ra) for n, m, p in C['pattes']]; E.ecrire('caramel')
    E = Export(); [E.objet(n, {'souple': r[n]}) for n in ('algue_0', 'algue_1', 'corail_0', 'corail_1', 'cerveau', 'gorgone', 'eponge', 'anemone', 'posidonie')]; E.ecrire('fonds')
