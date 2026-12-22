"""Vocabulaire de construction : planches, poutres, moellons, bardeaux, cordages, lanternes. Tout est un peu de travers, exprès."""
from commun import *
RV = np.random.default_rng(77)

BOIS = [lin(c) for c in ('#8f6b49', '#a27c55', '#7c5b3e', '#96795a')]; BOISG = [lin(c) for c in ('#8b7f6e', '#9c8d78', '#766b5d')]; SOMBRE = lin('#4e3827'); POUTRE = lin('#6d4c33')
SARCELLE = [lin(c) for c in ('#3f8c86', '#4b9d94', '#35786f')]; JAUNE = [lin(c) for c in ('#d8a243', '#e4b65c', '#c48d35')]; ROUGE = [lin(c) for c in ('#a63d30', '#b9503c', '#8f3128')]; CREME = [lin(c) for c in ('#dccba6', '#e6d8b8', '#cbb78f')]; BLEU = [lin(c) for c in ('#3c6a94', '#4a7ba6', '#335a80')]
PIERRE = [lin(c) for c in ('#8f9594', '#a3a79f', '#7b8288', '#99917f')]; PAILLE = [lin(c) for c in ('#c79d55', '#d8b46d', '#a97f40', '#b99454')]; FER = lin('#3b3a40'); LAITON = lin('#c2913f'); CORDE = lin('#c3a572')
LUEUR = lin('#ffbe5e')

def teinte(p, v=.16, r=RV):
    c = p[int(r.random() * len(p))] if isinstance(p, list) else p; k = 1 + (r.random() - .5) * 2 * v; return np.clip(c * k * (1 + (r.random(3) - .5) * v * .35), 0, 1)
def base(axe, ref=(0, 1, 0)):
    """rotation dont la colonne y suit axe et dont x reste horizontal si possible"""
    y = norm(axe); x = np.cross(y, ref); x = np.array([1., 0, 0]) if np.linalg.norm(x) < 1e-4 else norm(x); return np.stack([x, y, np.cross(x, y)], 1)

def lame(M, c, R, t, col, b=.018, ao=1., use=.38):
    """planche : t = (longueur selon x, largeur selon y, épaisseur selon z) dans le repère R ; chanfreins sur la face avant"""
    lx, ly, lz = np.asarray(t, float) / 2; b = min(b, ly * .3, lz * .8); pr = [(-ly, -lz), (ly, -lz), (ly, lz - b), (ly - b, lz), (-ly + b, lz), (-ly, lz - b)]; P, F, N_, C = [], [], [], []; col = np.asarray(col, float); cl = np.minimum(col * (1 + use) + use * .04, 1)
    for i in range(6):
        a, d = pr[i], pr[(i + 1) % 6]; k = len(P); n = np.array([0, d[1] - a[1], -(d[0] - a[0])]); n = n / np.linalg.norm(n); P += [(-lx, *a), (lx, *a), (lx, *d), (-lx, *d)]; N_ += [n] * 4; F += [(k, k + 1, k + 2), (k, k + 2, k + 3)]; C += [cl if i in (2, 4) else col] * 4
    for s in (-1, 1):
        k = len(P); P += [(s * lx, *q) for q in pr]; N_ += [(s, 0, 0)] * 6; C += [col * .8] * 6; F += [(k, k + i, k + i + 1) if s > 0 else (k, k + i + 1, k + i) for i in range(1, 5)]
    P, F, N_ = np.array(P), np.array(F), np.array(N_, float); R = np.asarray(R); fil = np.c_[P[:, 1] + P[:, 2] + RV.random() * 9, P[:, 0] + RV.random() * 9]
    f0 = F[0]; 
    if np.dot(np.cross(P[f0[1]] - P[f0[0]], P[f0[2]] - P[f0[0]]), N_[f0[0]]) < 0: F[:12] = F[:12][:, ::-1]
    f1 = F[-1]
    if np.dot(np.cross(P[f1[1]] - P[f1[0]], P[f1[2]] - P[f1[0]]), N_[f1[0]]) < 0: F[12:] = F[12:][:, ::-1]
    M.ajouter(P @ R.T + c, F, N_ @ R.T, np.array(C), ao, fil); return M

def poutre(M, a, b, w, h=None, col=None, tors=0., biseau=None, use=.4, ref=(0, 1, 0), fuseau=1.):
    a, b = np.asarray(a, float), np.asarray(b, float); h = h or w; col = teinte(POUTRE) if col is None else col; R = base(b - a, ref) @ ry(tors); return boite(M, (w, np.linalg.norm(b - a), h), (a + b) / 2, R, col, b=biseau or min(w, h) * .16, use=use, fuseau=(fuseau, fuseau))

def corde(M, a, b, r=.022, creux=0., n=9, col=CORDE):
    a, b = np.asarray(a, float), np.asarray(b, float); q = np.linspace(0, 1, n)[:, None]; tube(M, a + (b - a) * q - np.c_[q * 0, 4 * creux * q * (1 - q), q * 0], r, col, 5, bout=(True, True)); return M

def bardage(M, o, du, L, H, trous=(), larg=.30, ep=.07, cols=BOIS, lim=None, vertical=False, n=None, debord=.0, desordre=1., long=(1.7, 3.6), r=RV):
    """mur de planches ; o coin bas gauche vu de dehors, du direction horizontale, trous = [(u0, v0, u1, v1)] ; lim(v) = (u0, u1) pour les pignons"""
    o, du = np.asarray(o, float), norm(du); up = np.array([0, 1., 0]); n = np.cross(du, up) if n is None else np.asarray(n, float)
    A, B_ = (H, L) if not vertical else (L, H); k = max(1, round(A / larg)); la = A / k
    for i in range(k):
        s0 = i * la; sm = s0 + la / 2; seg = [(0., B_)]
        if lim and not vertical: u0, u1 = lim(sm); seg = [(u0, u1)]
        if lim and vertical: seg = [(0., lim(sm)[1])]
        for (u0, v0, u1, v1) in trous:
            p0, p1, q0, q1 = (v0, v1, u0, u1) if not vertical else (u0, u1, v0, v1)
            if sm < p0 or sm > p1: continue
            ns = []
            for a, b in seg: ns += [(a, min(b, q0)), (max(a, q1), b)]
            seg = [(a, b) for a, b in ns if b - a > .05]
        for a, b in seg:
            if b - a < .05: continue
            c = a
            while c < b - 1e-6:
                e = c + long[0] + (long[1] - long[0]) * r.random(); e = b if b - e < .7 else e; m = (c + e) / 2; pos = o + (du * m + up * sm if not vertical else du * sm + up * m) + n * (ep / 2 + .012 * r.random()); t = (r.random() - .5) * .022 * desordre
                ex, ey = (du, up) if not vertical else (up, -du); ex2 = ex * math.cos(t) + ey * math.sin(t); ey2 = -ex * math.sin(t) + ey * math.cos(t); lame(M, pos, np.stack([ex2, ey2, np.cross(ex2, ey2)], 1), (e - c - .012, la * (1.03 if debord == 0 else 1 + debord), ep), teinte(cols, r=r)); c = e
    return M

def moellons(M, o, du, L, H, ep=.35, taille=(.75, .42), cols=PIERRE, trous=(), n=None, r=RV, b=.06):
    """assise de grosses pierres irrégulières"""
    o, du = np.asarray(o, float), norm(du); up = np.array([0, 1., 0]); n = np.cross(du, up) if n is None else np.asarray(n, float); k = max(1, round(H / taille[1])); la = H / k; Rm = np.stack([du, up, n], 1)
    for i in range(k):
        u = -.0 - r.random() * taille[0] * .5
        while u < L:
            w = taille[0] * (.65 + .7 * r.random()); a, b_ = max(u, 0), min(u + w, L); u += w
            if b_ - a < .12: continue
            m, v = (a + b_) / 2, (i + .5) * la
            if any(t[0] < m < t[2] and t[1] < v < t[3] for t in trous): continue
            boite(M, (b_ - a - .02, la * (.96 + .1 * r.random()), ep * (1 + .25 * r.random())), o + du * m + up * v - n * ep * .5, Rm @ rz((r.random() - .5) * .06) @ ry((r.random() - .5) * .08), teinte(cols, .14, r), b=b, use=.28)
    return M

def toit(M, e0, e1, f0, f1, col=BOISG, rang=.55, larg=(.34, .62), ep=.055, fleche=.16, r=RV, dessous=True, long=1.5, desordre=1.):
    """pan de toit en bardeaux : e0→e1 l'égout, f0→f1 le faîte ; le faîte creuse un peu"""
    e0, e1, f0, f1 = (np.asarray(p, float) for p in (e0, e1, f0, f1)); H = np.linalg.norm((f0 + f1) / 2 - (e0 + e1) / 2); k = max(2, round(H / rang))
    def pt(u, v): p = (e0 * (1 - u) + e1 * u) * (1 - v) + (f0 * (1 - u) + f1 * u) * v; p = p.copy(); p[1] -= fleche * (4 * u * (1 - u)) * (.3 + .7 * v) - .10 * math.sin(v * 3.14) * -1 * fleche; return p
    for i in range(k):
        v0 = i / k; v1 = min(1., v0 + long / k); W = np.linalg.norm(pt(1, v0) - pt(0, v0)); u = -.03 - r.random() * .02
        while u < 1.0:
            w = (larg[0] + (larg[1] - larg[0]) * r.random()) / W; a, b = u, min(u + w, 1.03); u += w; m = (a + b) / 2
            if b - a < .012: continue
            pa, pb, h = pt(a, v0), pt(b, v0), pt(m, v1); ex = norm(pb - pa); ey = norm(h - pt(m, v0) - ex * np.dot(h - pt(m, v0), ex)); nn = np.cross(ex, ey); nn = nn if nn[1] > 0 else -nn; j = (r.random() - .5) * .09 * desordre; ex2 = ex * math.cos(j) + ey * math.sin(j); ey2 = np.cross(nn, ex2); l = np.linalg.norm(h - pt(m, v0)); c = (pt(m, v0) + h) / 2 + nn * (ep * 1.1 + .02 * r.random()) - ey * r.random() * .09 * desordre
            if np.dot(ey2, ey) < 0: ey2 = -ey2
            t = .07; ey3 = ey2 * math.cos(t) - nn * math.sin(t) * 1; nn3 = np.cross(ex2, ey3); nn3 = nn3 if np.dot(nn3, nn) > 0 else -nn3; x3 = np.cross(ey3, nn3); bardeau(M, c + nn * l * math.sin(t) * .5, x3, ey3, nn3, np.linalg.norm(pb - pa) * .97, l, ep, teinte(col, .2, r))
    if dessous:
        nu = 6; P, F = [], []
        for i in range(nu + 1):
            for v in (0, .5, 1): P.append(pt(i / nu, v) - [0, .02, 0])
        for i in range(nu):
            for q in range(2): a = i * 3 + q; F += [(a, a + 3, a + 1), (a + 1, a + 3, a + 4)]
        P = np.array(P); F = np.array(F); N_ = normales(P, F)
        if N_[:, 1].mean() > 0: F = F[:, ::-1]; N_ = -N_
        M.ajouter(P, F, N_, SOMBRE * 1.1, .7)
    return M
def bardeau(M, c, x, y, z, w, l, e, col):
    p = [c - x * w / 2 - y * l / 2, c + x * w / 2 - y * l / 2, c + x * w / 2 + y * l / 2, c - x * w / 2 + y * l / 2]; b = .018; h = z * e; P, F, N_, C = [], [], [], []; cl = np.minimum(col * 1.35 + .01, 1)
    def q(a, b_, c_, d, n, co): k = len(P); P.extend([a, b_, c_, d]); N_.extend([n] * 4); C.extend([co] * 4); f = [(k, k + 1, k + 2), (k, k + 2, k + 3)]; F.extend(f if np.dot(np.cross(b_ - a, c_ - a), n) > 0 else [g[::-1] for g in f])
    q(p[0] + h + y * b, p[1] + h + y * b, p[2] + h, p[3] + h, z, col); q(p[0] + h * .55, p[1] + h * .55, p[1] + h + y * b, p[0] + h + y * b, norm(z - y), cl); q(p[0], p[1], p[1] + h * .55, p[0] + h * .55, -y, col * .75); q(p[0], p[0] + h, p[3] + h, p[3], -x, col * .8); q(p[1], p[1] + h, p[2] + h, p[2], x, col * .8); q(p[0], p[1], p[2], p[3], -z, col * .5); P = np.array(P); d = P - c; M.ajouter(P, np.array(F), np.array(N_), np.array(C), 1., np.c_[d @ x + RV.random() * 9, d @ y + RV.random() * 9])

class Bati:
    """un bâtiment : une maille par matériau et des volumes de collision simplifiés"""
    def __init__(s): s.m = {}; s.col = Maille(); s.lampes = []; s.rep = {}
    def __getitem__(s, k): return s.m.setdefault(k, Maille())
    def mur(s, t, c, R=ID): boite(s.col, t, c, R, b=.001); return s
    def rampe(s, a, b, larg, ep=.12):
        """plan incliné de a vers b (points au milieu du dessus)"""
        a, b = np.asarray(a, float), np.asarray(b, float); y = norm(b - a); x = norm(np.cross(y, [0, 1, 0])); z = np.cross(x, y); z = z if z[1] > 0 else -z; boite(s.col, (larg, np.linalg.norm(b - a), ep), (a + b) / 2 - z * ep / 2, np.stack([np.cross(y, z), y, z], 1), b=.001); return s
    def lampe(s, p, f=1.): s.lampes.append([*map(float, p), f]); return s
    def poser(s, o, R=ID, t=(0, 0, 0), e=1.):
        for k, m in o.m.items(): s[k].fusion(m, R, t, e)
        s.col.fusion(o.col, R, t, e); R = np.asarray(R)
        for l in o.lampes: s.lampe(R @ (np.array(l[:3]) * e) + t, l[3])
        return s
    def ombrer(s, portee=1.2, force=.8, nb=16, sol=True, autres=()):
        tb = {k: m.tab() for k, m in s.m.items() if m.k}; sc = [(t['p'], t['f']) for k, t in tb.items() if k not in ('verre',)] + list(autres)
        for k, t in tb.items():
            if k in ('lumiere', 'braise', 'verre', 'vitre', 'jour'): continue
            a = occlusion(t['p'], t['n'], sc, portee, force, nb, False); q = 0; M = s.m[k]
            if sol: a = a * (.72 + .28 * lisse(-.05, .9, t['p'][:, 1]))
            for i, c in enumerate(M.c): m = len(c); c = c.copy(); c[:, 3] *= a[q:q + m]; M.c[i] = c; q += m
        return s
    def exporter(s, E, nom, pos=(0, 0, 0)):
        ex = dict(lampes=[[round(v, 3) for v in l] for l in s.lampes]) if s.lampes else {}
        i = E.objet(nom, {k: m for k, m in s.m.items() if m.k}, pos, extras=ex or None)
        for n, p in s.rep.items(): E.repere(f'{nom}_{n}', p, i)
        if s.col.k: E.objet('COL_' + nom, dict(uni=s.col), pos)
        return i

# ------------------------------------------------------------------ petits éléments partagés
def tonneau(B, r=.36, h=.95, c=(0, 0, 0), R=ID, couvercle=True, col=BOIS, n=12):
    M, m = B['bois'], B['metal']; ys = np.linspace(0, 1, 5); prof = r * (.80 + .20 * np.sin(ys * math.pi)); L = []
    for k in range(n):
        a0, a1 = (k + .04) / n * 2 * math.pi, (k + .96) / n * 2 * math.pi; P, F, N_ = [], [], []
        for i, y in enumerate(ys):
            for a in (a0, a1): P.append((prof[i] * math.cos(a), y * h, prof[i] * math.sin(a))); N_.append((math.cos(a), (.5 - y) * -.0, math.sin(a)))
        for i in range(4): a = i * 2; F += [(a, a + 2, a + 1), (a + 1, a + 2, a + 3)]
        M.ajouter(np.array(P) @ np.asarray(R).T + c, F, np.array(N_) @ np.asarray(R).T, teinte(col, .14), ao=np.repeat([.7, .9, 1, 1, .95], 2))
    for y in (0.02, .98): tour(M, [(0.001, y * h - .03 * (y > .5)), (prof[0] * .97, y * h - .03 * (y > .5))][::1 if y < .5 else -1], teinte(col, .1) * .8, n, c, R)
    for y in (.14, .30, .70, .86): q = r * (.80 + .20 * math.sin(y * math.pi)) + .006; tour(m, [(q - .012, (y - .028) * h), (q + .012, (y - .024) * h), (q + .012, (y + .024) * h), (q - .012, (y + .028) * h)], FER, n, c, R)
    return B
def lanterne(B, c=(0, 0, 0), e=1., force=1.):
    """lanterne suspendue : c = point d'accroche"""
    c = np.asarray(c, float); m, l = B['metal'], B['lumiere']; o = c - np.array([0, .46 * e, 0]); tour(m, [(.0, .0), (.105, .0), (.115, .03), (.08, .05)], FER * 1.2, 8, o, ID * e if False else ID) if e == 1 else tour(m, [(a * e, b * e) for a, b in [(.0, .0), (.105, .0), (.115, .03), (.08, .05)]], FER * 1.2, 8, o)
    tour(l, [(.055 * e, .05 * e), (.085 * e, .09 * e), (.09 * e, .20 * e), (.065 * e, .27 * e)], LUEUR, 8, o); tour(m, [(.10 * e, .265 * e), (.115 * e, .28 * e), (.05 * e, .36 * e), (.025 * e, .38 * e), (.03 * e, .40 * e), (.0, .41 * e)], LAITON * .8, 8, o)
    for k in range(4): a = k * math.pi / 2 + .4; d = np.array([math.cos(a), 0, math.sin(a)]) * .094 * e; tube(m, [o + d + [0, .03 * e, 0], o + d * 1.08 + [0, .15 * e, 0], o + d + [0, .28 * e, 0]], .008 * e, FER * 1.2, 4)
    tube(m, [o + [.05 * e * math.cos(t), .41 * e + .05 * e * math.sin(t), 0] for t in np.linspace(0, 3.14, 7)], .008 * e, FER * 1.2, 4); B.lampe(o + [0, .15 * e, 0], force); return B
def fenetre(B, c, du, l=.9, h=1.0, n=None, volets=None, cadre=None, r=RV, mat='vitre'):
    """fenêtre à petits bois ; c centre sur le nu du mur"""
    c, du = np.asarray(c, float), norm(du); up = np.array([0, 1., 0]); n = np.cross(du, up) if n is None else np.asarray(n, float); cadre = teinte(cadre if cadre is not None else CREME, .08); R = np.stack([du, up, n], 1); boite(B[mat], (l, h, .03), c + n * .02, R, LUEUR * .95, b=.002, use=0)
    for s in (-1, 1): boite(B['peint'], (.11, h + .2, .15), c + du * s * (l / 2 + .03) + n * .06, R @ rz((r.random() - .5) * .04), cadre, b=.02); boite(B['peint'], (l + .28, .12, .17), c + up * s * (h / 2 + .04) + n * .07, R @ rz((r.random() - .5) * .03), cadre, b=.02)
    boite(B['peint'], (.045, h, .06), c + n * .05, R, cadre, b=.008); boite(B['peint'], (l, .045, .06), c + n * .05 + up * h * .04, R, cadre, b=.008)
    if volets is not None:
        for s in (-1, 1):
            R2 = R @ ry(s * -.22 + (r.random() - .5) * .1); o = c + du * s * (l / 2 + .10 + l * .27) + n * .15
            for k in range(3): lame(B['peint'], o + R2 @ np.array([(k - 1) * l * .175, 0, 0]), R2 @ rz(math.pi / 2), (h * 1.04, l * .168, .045), teinte(volets, .1))
            for y in (-.3, .3): lame(B['peint'], o + up * y * h + n * .04, R2, (l * .5, .09, .035), teinte(volets, .1) * .8)
    return B
def porte(B, c, du, l=1.05, h=2.1, n=None, col=ROUGE, cadre=POUTRE, ouverte=0., r=RV):
    c, du = np.asarray(c, float), norm(du); up = np.array([0, 1., 0]); n = np.cross(du, up) if n is None else np.asarray(n, float); R = np.stack([du, up, n], 1); k = 5
    if ouverte: R = R @ ry(ouverte); o = c - du * l / 2 + R @ np.array([l / 2, 0, 0])
    else: o = c
    for i in range(k): lame(B['peint'], o + R @ np.array([(i - (k - 1) / 2) * l / k, h / 2, .03]), R @ rz(math.pi / 2), (h - .03 * r.random(), l / k * .97, .07), teinte(col, .12))
    for y in (.35, h - .4): lame(B['metal'], o + R @ np.array([-.04, y, .075]), R, (l * .84, .075, .02), FER * 1.3)
    boule(B['metal'], .045, o + R @ np.array([l * .36, h * .48, .11]), LAITON, 8, 6)
    if cadre is not None:
        R0 = np.stack([du, up, n], 1)
        for s in (-1, 1): boite(B['bois'], (.19, h + .16, .24), c + du * s * (l / 2 + .10) + up * (h / 2 + .02) + n * .05, R0 @ rz(s * .012), teinte(cadre, .1), b=.035)
        boite(B['bois'], (l + .62, .24, .28), c + up * (h + .12) + n * .06, R0 @ rz(.015), teinte(cadre, .1), b=.04)
    return B
def caisse(B, t=.7, c=(0, 0, 0), R=ID, col=BOIS, ouverte=False):
    c = np.asarray(c, float); R = np.asarray(R); h = t * .8; M = B['bois']; boite(M, (t * .92, h * .92, t * .92), c + R @ np.array([0, h / 2, 0]), R, teinte(col, .1) * .75, b=.01)
    for ax in range(2):
        for s in (-1, 1):
            Rf = R @ ry(ax * math.pi / 2) @ (ry(math.pi) if s < 0 else ID)
            for k in range(3): lame(M, c + Rf @ np.array([0, (k + .5) * h / 3, t * .47]), Rf, (t * .98, h / 3 * .95, .035), teinte(col, .14))
            for q in (-1, 1): lame(M, c + Rf @ np.array([q * t * .43, h / 2, t * .50]), Rf @ rz(math.pi / 2), (h, .10, .035), teinte(col, .1) * 1.08)
    if not ouverte: 
        for k in range(4): lame(M, c + R @ np.array([0, h + .0, (k - 1.5) * t / 4]), R @ rx(-math.pi / 2), (t, t / 4 * .95, .035), teinte(col, .14))
    return B
def chope(B, c, e=1.): c = np.asarray(c, float); tour(B['bois'], [(.0, .0), (.05 * e, 0), (.045 * e, .13 * e), (.038 * e, .13 * e), (.036 * e, .11 * e), (0, .11 * e)], BOIS[1], 9, c); tour(B['metal'], [(.051 * e, .02 * e), (.054 * e, .035 * e), (.050 * e, .05 * e)], FER * 1.4, 9, c); tube(B['bois'], [c + [.045 * e + .035 * e * math.sin(t), .065 * e + .042 * e * math.cos(t), 0] for t in np.linspace(.2, 2.9, 6)], .008 * e, BOIS[0], 5); return B
def bouteille(M, c, col, h=.28, r=.04): tour(M, [(0, 0), (r, 0), (r, h * .55), (r * .35, h * .72), (r * .35, h), (0, h)], col, 8, c); return M
def drapeau(B, a, L=2.4, h=.8, col=SOMBRE * .5, n=10): pass
