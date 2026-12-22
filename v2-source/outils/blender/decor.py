"""Petites scènes semées sur l'île et bêtes à terre : coque échouée, barque retournée, tente, cairn, coffre vide, noix et palmes tombées, poules, crabes."""
import sys; from cap import *
from faune import yeux, nageoire
GRIS = [lin('#8a8470'), lin('#77705e'), lin('#958c76'), lin('#6b6a58')]; TOILE = lin('#cbb98f')

def coque():
    """avant d'une chaloupe éventrée, à demi prise dans le sable ; avant vers +z"""
    B = Bati(); M = B['bois']; r = np.random.default_rng(4); L = 3.3
    def f(t, a): w = 1.35 * (1 - max(0, t) ** 2.4) ** .75; h = 1.55 + .75 * max(t, 0) ** 2; an = a * math.pi / 2; return np.array([w * math.sin(an) ** .62, h * (1 - math.cos(an)) ** .75, t * L + .55 * t * a * (t > 0)])
    cas = r.random((2, 8, 11)); bordages(M, f, 11, 8, lambda k: teinte([SARCELLE[0] * .55 + GRIS[0] * .45] if k == 6 else GRIS, .16), .05, t0=-.45, trou=lambda s, k, i: cas[(s + 1) // 2, k, i] < .06 + (.9 if i < 2 + (k * 5 + s) % 4 else 0) + .5 * (s > 0 and 3 < i < 7 and k > 3))
    for t in np.linspace(-.42, .84, 9):
        for s in (-1, 1): tube(M, [f(t, a) * [s * .95, 1, 1] + [0, .06, 0] for a in np.linspace(.04, .6 + .42 * r.random(), 7)], .058, teinte(GRIS) * .75, 6)
    q = np.linspace(-.75, 1, 9); [poutre(M, f(a, 0) - [0, .07, 0], f(b, 0) - [0, .07, 0], .14, .2, teinte(GRIS) * .7, ref=(1, 0, 0)) for a, b in zip(q, q[1:])]; poutre(M, f(1, 0), f(1, 1) + [0, .45, .16], .15, .2, teinte(GRIS) * .7, ref=(1, 0, 0))
    lame(M, (.1, .95, .3), rx(-math.pi / 2) @ rz(.12), (2.3, .3, .06), teinte(GRIS)); lame(M, (1.9, .06, -2.6), rx(-math.pi / 2) @ rz(.9), (2.1, .28, .06), teinte(GRIS)); lame(M, (-1.5, .05, -3.0), rx(-math.pi / 2) @ rz(-.5), (1.6, .26, .06), teinte(GRIS))
    for z in (-1.0, .6, 2.0): B.mur((2.0 - .5 * (z > 1.5), 1.3, 1.5), (0, .55, z))
    return B

def barque_morte():
    """barque retournée sur deux rondins, coque à refaire"""
    B = Bati(); T = Bati(); r = np.random.default_rng(7); cas = r.random((2, 7, 12)); bordages(T['bois'], f_barque, 12, 7, lambda k: teinte([lin('#8b6a49'), lin('#7d5d40')]) if k < 4 else teinte([ROUGE[0] * .7 + GRIS[0] * .3] if k < 6 else CREME, .08), .035, trou=lambda s, k, i: cas[(s + 1) // 2, k, i] < .03 or (s > 0 and 5 < i < 8 and 2 < k < 5))
    q = np.linspace(-1, 1, 11); [poutre(T['bois'], f_barque(a, 0) - [0, .05, 0], f_barque(b, 0) - [0, .05, 0], .09, .14, teinte(POUTRE), ref=(1, 0, 0)) for a, b in zip(q, q[1:])]
    p = T['bois'].tab()['p']; haut = p[:, 1].max(); B['bois'].fusion(T['bois'], rz(math.pi), (0, haut + .24, 0))
    for z in (-1.0, 1.0): tube(B['bois'], [(-1.3, .13, z), (1.3, .15, z + .05)], .13, teinte(POUTRE), 9)
    tour(B['peint'], [(.10, .02), (.13, .03), (.14, .24), (.12, .24), (.11, .06), (0, .06)], SARCELLE[0], 12, (1.55, 0, .5)); poutre(B['bois'], (1.52, .1, .48), (1.72, .52, .58), .035, .035, BOIS[1]); poutre(B['bois'], (-1.5, .05, -1.4), (-1.15, .05, 1.5), .06, .05, teinte(BOIS)); lame(B['peint'], (-1.13, .06, 1.75), rx(-math.pi / 2) @ rz(-.12), (.20, .55, .035), ROUGE[0])
    B.mur((1.5, 1.1, 3.6), (0, .5, 0)); return B

def cairn():
    """tas de pierres et hampe, au sommet ; le pavillon est ajouté par le jeu"""
    B = Bati(); r = np.random.default_rng(2); y = 0
    for k in range(9): a = k * 2.4; w = .50 - .03 * k; boite(B['pierre'], (w * 1.3, .26, w), (math.cos(a) * .34, .10 + .03 * (k % 2), math.sin(a) * .34), ry(a * 1.7) @ rz(.1 * r.normal()), teinte(PIERRE), b=.08)
    for k in range(6): a = k * 1.9 + .4; boite(B['pierre'], (.46, .22, .36), (math.cos(a) * .20, .34 + .02 * k, math.sin(a) * .20), ry(a), teinte(PIERRE), b=.07)
    for k, (w, yy) in enumerate(((.46, .56), (.36, .74), (.26, .89), (.17, 1.0))): boite(B['pierre'], (w, .17, w * .8), (.03 * (-1) ** k, yy, .02), ry(k * 1.3), teinte(PIERRE), b=.06)
    poutre(B['bois'], (.32, -.2, -.1), (.42, 4.1, -.2), .11, .11, teinte(POUTRE), ref=(0, 0, 1), fuseau=.7); boule(B['metal'], (.07, .07, .07), (.42, 4.16, -.2), LAITON, 10, 8)
    B.mur((1.1, .9, 1.0), (0, .4, 0)); B.rep['hampe'] = (.42, 4.1, -.2); return B

def tente():
    """abri d'une vieille voile, ouverture vers +z"""
    B = Bati(); M = B['bois']; H = 1.95; Z = 1.45; X = 1.55
    for z in (-Z, Z):
        for s in (-1, 1): poutre(M, (s * (X - .05), -.1, z), (-s * .12, H + .22, z), .075, .075, teinte(POUTRE), ref=(0, 0, 1))
        corde(M, (-.05, H + .02, z), (.05, H - .08, z), .03, 0)
    poutre(M, (0, H, -Z - .25), (0, H + .03, Z + .3), .085, .085, teinte(POUTRE), ref=(1, 0, 0))
    for s in (-1, 1):
        P, F, C = [], [], []; nu, nv = 14, 9
        for i in range(nu + 1):
            for j in range(nv + 1):
                u, v = i / nu, j / nv; z = (u - .5) * 2 * (Z + .12); cr = .16 * math.sin(math.pi * u) * math.sin(math.pi * v) + .035 * math.sin(u * 17 + v * 3) * v; x = s * (.04 + (X + .18) * v - cr * .6); y = H + .07 - (H + .02) * v - cr * .7; P.append((x, max(y, .015), z)); ray = .5 + .5 * math.sin(u * 2 * math.pi * 3.5); C.append((TOILE if ray > .30 else lin('#a7523f')) * (.92 - .25 * v ** 3 + .12 * bruit3(np.array([x * 3, y * 3, z * 3]))))
        for i in range(nu):
            for j in range(nv): a = i * (nv + 1) + j; F += [(a, a + 1, a + nv + 1), (a + 1, a + nv + 2, a + nv + 1)] if s > 0 else [(a, a + nv + 1, a + 1), (a + 1, a + nv + 1, a + nv + 2)]
        B['tissu'].ajouter(P, F, None, np.array(C)); B.mur((.12, 1.9, 2 * Z), (s * .95, .75, 0), rz(s * .62))
        for z in (-Z, 0, Z): poutre(M, (s * (X + .15), -.05, z), (s * (X + .28), .22, z), .05, .05, teinte(POUTRE), ref=(0, 0, 1))
    B.mur((2.4, 1.4, .1), (0, .6, -Z)); boite(B['tissu'], (.82, .10, 1.85), (-.42, .07, -.25), ry(.05), lin('#7d8a5a'), b=.045); boite(B['tissu'], (.80, .06, 1.1), (-.42, .135, -.55), ry(.06), lin('#b5744c'), b=.03); boite(B['tissu'], (.52, .16, .30), (-.40, .16, .52), ry(.1), CREME[1], b=.07); caisse(B, .46, (.62, 0, -.85), ry(.3)); lanterne(B, (.0, H - .12, .5), 1.0); bouteille(B['verrec'] if False else B['peint'], (.58, .46, -.78), lin('#2f6b4a')); return B

def coffre():
    """coffre ouvert, vide : quelqu'un est passé avant"""
    B = Bati(); M = B['bois']; c = teinte(BOIS) * .8
    for (t, p) in (((1.0, .07, .62), (0, .05, 0)), ((1.0, .46, .07), (0, .27, .28)), ((1.0, .46, .07), (0, .27, -.28)), ((.07, .46, .60), (-.47, .27, 0)), ((.07, .46, .60), (.47, .27, 0))): boite(M, t, p, ID, c, b=.02)
    n = 7
    for i in range(n): a = math.pi * (i + .5) / n; d = np.array([0, math.sin(a) * .28, -math.cos(a) * .31]); R = rx(-1.85); boite(M, (1.0, .15, .055), np.array([0, .52, -.31]) + R @ (np.array([0, 0, .31]) + d), R @ rx(math.pi / 2 - a), teinte(BOIS) * .85, b=.015)
    for x in (-.36, .36): [boite(B['metal'], (.09, .48, .03), (x, .27, s * .325), ID, LAITON * .7, b=.01) for s in (-1, 1)]
    boite(B['metal'], (.16, .15, .04), (0, .42, .325), ID, LAITON, b=.02); boule(B['uni'], (.40, .05, .22), (0, .09, 0), lin('#d8b67a'), 12, 6, bosse=.2, f=8); B.mur((1.0, .5, .62), (0, .25, 0)); return B

def noix():
    M = Maille(); c = lin('#6b4a2e')
    for (x, z, r, k) in ((0, 0, .115, 1.), (.27, .10, .105, 1.25), (.06, .30, .11, .85)): boule(M, (r, r * .92, r * 1.1), (x, r * .72, z), c * k, 10, 7, bosse=.10, f=3)
    return M
def palme():
    """palme sèche tombée au sol"""
    M = Maille(); L = 2.3; a = [np.array([.10 * math.sin(t * 2), .05 + .20 * math.sin(math.pi * t) ** 2 * .7, (t - .5) * L]) for t in np.linspace(0, 1, 9)]; tube(M, a, [.030, .028, .025, .022, .019, .015, .012, .008, .004], lin('#8d6a3a'), 5)
    for k in range(17):
        t = .12 + .86 * k / 16; p = np.array([.10 * math.sin(t * 2), .05 + .20 * math.sin(math.pi * t) ** 2 * .7, (t - .5) * L]); l = .62 * math.sin(math.pi * min(1, t * .85 + .16)) ** .7
        for s in (-1, 1):
            e = p + np.array([s * l * .80, -p[1] + .012 + .05 * ((k * 7 + s) % 3 == 0), l * .55]); m = (p + e) / 2 + [0, .055, 0]; w = np.array([0, 0, .042]); col = lin('#b9934e') * (.75 + .5 * ((k * 5) % 7) / 7); P = [p - w * .5, p + w * .5, m - w, m + w, e]; F = [(0, 1, 3), (0, 3, 2), (2, 3, 4)]; F = F if s < 0 else [f[::-1] for f in F]; M.ajouter(P, F, np.tile(norm(np.array([s * .25, 1, 0])), (5, 1)), np.array([col * .7, col * .7, col, col, col * 1.15]))
    return M
def poule(k):
    c, q, a = [(lin('#e9dfc8'), lin('#c9bb9c'), lin('#f4eee0')), (lin('#a5532c'), lin('#2e3b34'), lin('#c46a37')), (lin('#4a4038'), lin('#2a2a30'), lin('#6b5a4a'))][k]; r_, jo = lin('#c23a2c'), lin('#e0a03a'); S = Sculpture()
    S.oeuf((0, .235, -.01), (.092, .100, .150), c, .02).oeuf((0, .205, .075), (.074, .080, .075), a, .04).cone((0, .27, -.10), (0, .385, -.205), .055, .028, q, .04).oeuf((0, .37, -.215), (.018, .075, .055), q, .02, rx(-.5))
    for s in (-1, 1): S.oeuf((s * .080, .245, -.03), (.022, .062, .105), c * .82, .012, rx(.15)).cone((s * .038, .16, .0), (s * .040, .105, .01), .030, .016, c, .02)
    M = S.mailler(.012, 1100, None, 1, .2)
    for s in (-1, 1): tube(M, [(s * .040, .12, .01), (s * .042, .012, .0)], .0085, jo, 5); [tube(M, [(s * .042, .012, .0), (s * .042 + dx, .006, dz)], .0065, jo, 4) for dx, dz in ((.0, .062), (.034, .048), (-.034, .048), (0, -.032))]
    T = Sculpture(); T.cone((0, -.05, -.035), (0, .085, .025), .052, .034, a, .02).oeuf((0, .115, .034), (.036, .038, .044), a, .015); t = T.mailler(.0095, 620, None, 1, .1); tube(t, [(0, .108, .068), (0, .100, .104)], [.015, .003], jo, 6); nageoire(t, [(0, .135, .0), (0, .168, -.004), (0, .160, .018), (0, .188, .028), (0, .168, .042), (0, .176, .060), (0, .140, .066)], r_); boule(t, (.008, .020, .010), (0, .078, .072), r_, 7, 6); yeux(t, .030, .122, .050, .0085, lin('#e8b03c')); return M, t
def crabe():
    c, v = lin('#d5562f'), lin('#f0b07a'); S = Sculpture(); S.oeuf((0, .062, 0), (.088, .036, .064), c, .01).oeuf((0, .050, .006), (.074, .028, .054), v, .02); M = S.mailler(.0075, 620, None, 1, .15); no = lin('#14110f')
    for s in (-1, 1):
        tube(M, [(s * .026, .082, .050), (s * .030, .118, .058)], .0055, c, 5); boule(M, (.012, .012, .012), (s * .030, .122, .060), no, 7, 5)
        for k in range(4): z = .036 - k * .028; a = .5 - k * .36; tube(M, [(s * .072, .056, z), (s * .130, .088, z + .035 * a * 2), (s * .172, .004, z + .055 * a * 2)], [.011, .009, .003], c * (.85 + .08 * k), 5)
        tube(M, [(s * .066, .058, .048), (s * .118, .072, .082), (s * .092, .066, .122)], [.012, .013, .014], c, 6); boule(M, (.020, .015, .030), (s * .080, .066, .145), c * 1.1, 8, 6); tube(M, [(s * .072, .068, .165), (s * .052, .066, .190)], [.012, .003], v, 5); tube(M, [(s * .092, .062, .165), (s * .074, .060, .194)], [.008, .002], v, 5)
    return M

if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    liste = dict(coque=(coque, .8), barque_morte=(barque_morte, .8), cairn=(cairn, .5), tente=(tente, 1.), coffre=(coffre, .3)); betes = dict(noix=noix, palme=palme, poule_0=lambda: poule(0), poule_1=lambda: poule(1), poule_2=lambda: poule(2), crabe=crabe)
    def fab(n):
        if n in betes: return betes[n]()
        f, p = liste[n]; b = f(); b.ombrer(p, .85, 12, True); return b
    with ProcessPoolExecutor(4, mp_context=mp.get_context('fork')) as ex: r = dict(zip([*liste, *betes], ex.map(fab, [*liste, *betes])))
    E = Export()
    for n in liste: print(n, sum(m.nb() for m in r[n].m.values())); r[n].exporter(E, n)
    for n in betes:
        if n.startswith('poule'): c, t = r[n]; print(n, c.nb(), t.nb()); E.objet(n, {'uni': c}); E.objet(n + '_tete', {'uni': t})
        else: print(n, r[n].nb()); E.objet(n, {'uni': r[n]})
    E.ecrire('decor')
