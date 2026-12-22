"""Le cap et la mer : phare, maison d'Anselme, établi, barque à voile, épave, menhirs, tremplin de Caramel."""
import sys; from charpente import *
BLANC = [lin(c) for c in ('#e9e1cf', '#ded4bf', '#f1ead9')]; ROUGEP = [lin(c) for c in ('#b5412f', '#a63a2b', '#c24e39')]; CUIVRE = lin('#5fa08c')

def secteur(B, mat, r0, r1, a0, a1, y0, y1, col, ao=1.):
    """bloc de maçonnerie courbe"""
    g = .012; a0 += g / r1; a1 -= g / r1; P = []; m = (a0 + a1) / 2
    for r in (r0, r1):
        for a in (a0, m, a1):
            for y in (y0 + .012, y1 - .012): P.append((math.cos(a) * r, y, math.sin(a) * r))
    P = np.array(P); q = lambda a, b, c, d: [(a, b, c), (a, c, d)]; F = np.array(q(6, 7, 9, 8) + q(8, 9, 11, 10) + q(0, 2, 3, 1) + q(2, 4, 5, 3) + q(1, 3, 9, 7) + q(3, 5, 11, 9) + q(0, 6, 8, 2) + q(2, 8, 10, 4) + q(0, 1, 7, 6) + q(4, 10, 11, 5)); c = P.mean(0); nn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); inv = np.einsum('ij,ij->i', nn, P[F].mean(1) - c) < 0; F[inv] = F[inv][:, ::-1]; V, G, N_ = facettes(P, F); B[mat].ajouter(V, G, N_, col, ao)

def phare():
    B = Bati(); H = 14.4; R = lambda y: 3.35 - .85 * lisse(0, H, y) ** .8 + .55 * math.exp(-y * 1.1); ni = 24; pa = 3.6; r = RV
    # maçonnerie peinte, bandes rouges et blanches
    for i in range(ni):
        y0, y1 = -.8 + (H + .8) * i / ni, -.8 + (H + .8) * (i + 1) / ni; n = 15; band = int((y0 + .8) / 3.05) % 2; cols = PIERRE if y1 < 1.0 else (ROUGEP if band else BLANC); ym = (y0 + y1) / 2
        for k in range(n):
            a0 = (k + .5 * (i % 2)) / n * 2 * math.pi; a1 = a0 + 2 * math.pi / n; m = (a0 + a1) / 2; dm = abs(math.atan2(math.sin(m - math.pi / 2), math.cos(m - math.pi / 2)))
            if dm < .27 and 0 < ym < 2.45: continue
            if any(abs(math.atan2(math.sin(m - aw), math.cos(m - aw))) < .20 and abs(ym - yw) < .62 for aw, yw in FEN): continue
            e = .05 * r.random(); secteur(B, 'peint' if y1 >= 1. else 'pierre', R(ym) - .5, R(ym) + e, a0, a1, y0, y1, teinte(cols if r.random() > .06 else PIERRE, .07))
    n = 30; P, F, N_, C = [], [], [], []   # paroi intérieure
    for i in range(ni + 1):
        y = -.1 + (H + .1) * i / ni
        for k in range(n + 1): a = k / n * 2 * math.pi; P.append((math.cos(a) * (R(y) - .66), y, math.sin(a) * (R(y) - .66))); N_.append((-math.cos(a), 0, -math.sin(a))); C.append(lin('#b7a98e') * (.8 + .3 * bruit3(np.array([math.cos(a) * 3, y * 2, math.sin(a) * 3]))))
    for i in range(ni):
        for k in range(n):
            a = (k + .5) / n * 2 * math.pi; y = -.1 + (H + .1) * (i + .5) / ni
            if (abs(a - math.pi / 2) < .24 and y < 2.35) or any(abs(math.atan2(math.sin(a - aw), math.cos(a - aw))) < .17 and abs(y - yw) < .5 for aw, yw in FEN): continue
            q = i * (n + 1) + k; F += [(q, q + 1, q + n + 1), (q + 1, q + n + 2, q + n + 1)]
    B['pierre'].ajouter(P, F, np.array(N_), np.array(C), .8)
    for aw, yw in FEN: d = np.array([math.cos(aw), 0, math.sin(aw)]); fenetre(B, d * (R(yw) - .10) + [0, yw, 0], np.cross([0, 1, 0], d), .55, .9, n=d); boite(B['jour'], (.55, .9, .03), d * (R(yw) - .24) + [0, yw, 0], np.stack([np.cross([0, 1, 0], d), [0, 1, 0], d], 1), LUEUR, b=.002)
    # socle, porte, perron
    tour(B['pierre'], [(R(0) + .7, -.9), (R(0) + .62, .10), (R(0) + .1, .16)], PIERRE[0], 20, plat=True); o = np.array([0, .12, R(1) + .02])
    for s in (-1, 1): moellons(B['pierre'], (s * .62 if s > 0 else -1.0, 0, R(1) + .18), (1, 0, 0), .38, 2.4, .7, (.4, .4))
    for k in range(5): a = math.pi * (k + .5) / 5; boite(B['pierre'], (.42, .34, .7), (math.cos(a) * .82, 2.35 + math.sin(a) * .45, R(1) - .1), rz(a - math.pi / 2), teinte(PIERRE), b=.05)
    Rp = ry(-1.15); 
    for i in range(4): lame(B['peint'], np.array([.6, 1.22, R(1) + .22]) + Rp @ np.array([.13 + i * .26, 0, 0]), Rp @ rz(math.pi / 2), (2.1, .25, .07), teinte(SARCELLE, .12))
    for i in range(2): boite(B['pierre'], (2.4 + .7 * i, .16, .5 + .1 * i), (0, .04 - .14 * i, R(0) + .55 + .38 * i), ID, teinte(PIERRE), b=.04)
    tour(B['pierre'], [(0, .13), (R(0) - .4, .12)][::-1], PIERRE[3], 20); B.rampe((0, .14, R(0) - .1), (0, -.35, R(0) + 1.7), 2.2)
    # escalier en colimaçon : quatre tours
    nm = 20; tot = int(H / pa * nm); tube(B['pierre'], [(0, 0, 0), (0, H + 1.2, 0)], .32, BLANC[1], 10)
    for i in range(tot):
        a = A0 + i / nm * 2 * math.pi; y = .13 + (i + 1) * (H - .13) / tot; ri = R(y) - .68; d = np.array([math.cos(a), 0, math.sin(a)]); la = np.array([-d[2], 0, d[0]]); P = [d * .28 - la * .06, d * .28 + la * .12, d * ri - la * ri * .17, d * ri + la * ri * .17]; h = .10; V = [p + [0, y - h, 0] for p in P] + [p + [0, y, 0] for p in P]; F = [(4, 5, 7), (4, 7, 6), (0, 3, 1), (0, 2, 3), (0, 4, 6), (0, 6, 2), (1, 3, 7), (1, 7, 5), (2, 6, 7), (2, 7, 3)]; V = np.array(V); F = np.array(F); c = V.mean(0); nn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); inv = np.einsum('ij,ij->i', nn, V[F].mean(1) - c) < 0; F[inv] = F[inv][:, ::-1]; V2, F2, N2 = facettes(V, F); B['bois'].ajouter(V2, F2, N2, teinte(BOIS, .12))
        # collision : rampe continue par petits plans
        a2 = a + 2 * math.pi / nm; y2 = y + (H - .13) / tot; q = lambda a_, r_, y_: np.array([math.cos(a_) * r_, y_, math.sin(a_) * r_]); V = np.array([q(a, .1, y), q(a, ri + .3, y), q(a2, ri + .3, y2), q(a2, .1, y2)]); B.col.ajouter(V, [(0, 2, 1), (0, 3, 2)])
    B.mur((.42, H + 1, .42), (0, H / 2, 0))
    for i in range(tot // 2): a = A0 + i * 2 / nm * 2 * math.pi; y = .13 + (i * 2 + 1) * (H - .13) / tot; ri = R(y) - .76; d = np.array([math.cos(a), 0, math.sin(a)]); a2 = a + 4 * math.pi / nm; d2 = np.array([math.cos(a2), 0, math.sin(a2)]); y2 = y + 2 * (H - .13) / tot; tube(B['bois'], [d * ri + [0, y + .95, 0], d2 * ri + [0, y2 + .95, 0]], .035, teinte(POUTRE), 6)
    for y in (2.6, 7.2, 11.6): a = y * 1.7; d = np.array([math.cos(a), 0, math.sin(a)]); lanterne(B, d * (R(y) - .85) + [0, y + .9, 0], .8, .8)
    # murs : anneau de panneaux (ouvert à la porte)
    for lvl in range(5):
        y0 = lvl * 3.0
        for k in range(18):
            a = (k + .5) / 18 * 2 * math.pi; 
            if lvl == 0 and abs(a - math.pi / 2) < .20: continue
            ym = y0 + 1.3; B.mur((2 * math.pi * R(ym) / 18 * 1.05, 3.05, .5), (math.cos(a) * (R(ym) - .22), ym, math.sin(a) * (R(ym) - .22)), ry(math.pi / 2 - a))
    B.mur((1.6, 1.2, .5), (0, 3.1, R(2) - .2))
    # galerie
    ng = 24; rg = 4.0; ai = 2.12; trou = lambda a: 0 < ((a - (A0 + (tot - 9) / nm * 2 * math.pi)) % (2 * math.pi)) < 9.2 / nm * 2 * math.pi
    for k in range(ng):
        a0, a1 = k / ng * 2 * math.pi, (k + 1) / ng * 2 * math.pi; m = (a0 + a1) / 2; secteur(B, 'bois', ai - .1, rg, a0, a1, H - .02, H + .10, teinte(BOISG + BOIS[:1], .12)); d = np.array([math.cos(m), 0, math.sin(m)])
        if k % 2 == 0: poutre(B['bois'], d * (R(H) - .1) + [0, H - 1.1, 0], d * (rg - .25) + [0, H - .05, 0], .16, .16, teinte(POUTRE))
        if not trou(m): secteur(B, 'bois', .25, ai - .08, a0, a1, H - .02, H + .09, teinte(BOIS, .1)); V = np.array([[math.cos(a) * r_, H + .10, math.sin(a) * r_] for a, r_ in ((a0, .2), (a0, ai), (a1, ai), (a1, .2))]); B.col.ajouter(V, [(0, 2, 1), (0, 3, 2)])
        V = np.array([[math.cos(a) * r_, H + .10, math.sin(a) * r_] for a, r_ in ((a0, ai - .1), (a0, rg), (a1, rg), (a1, ai - .1))]); B.col.ajouter(V, [(0, 2, 1), (0, 3, 2)])
        dg = np.array([math.cos(a0), 0, math.sin(a0)]) * (rg - .12); dh = np.array([math.cos(a1), 0, math.sin(a1)]) * (rg - .12); poutre(B['metal'], dg + [0, H + .1, 0], dg + [0, H + 1.12, 0], .05, .05, FER * 1.2); [tube(B['metal'], [dg + [0, H + y, 0], dh + [0, H + y, 0]], w, c, 6, bout=(False, False)) for y, w, c in ((1.14, .045, ROUGEP[0]), (.78, .02, FER * 1.2), (.44, .02, FER * 1.2))]
        B.mur((1.12, 2.4, .12), np.array([math.cos(m), 0, math.sin(m)]) * (rg + .02) + [0, H + 1.2, 0], ry(math.pi / 2 - m))
    # chambre de la lanterne : vitrage, coupole de cuivre
    np_ = 10; Ht = 2.7
    for k in range(np_):
        a0, a1 = (k + .5) / np_ * 2 * math.pi, (k + 1.5) / np_ * 2 * math.pi; m = (a0 + a1) / 2; dp = abs(math.atan2(math.sin(m - AP), math.cos(m - AP))) < .3; p0, p1 = np.array([math.cos(a0), 0, math.sin(a0)]) * ai, np.array([math.cos(a1), 0, math.sin(a1)]) * ai; poutre(B['peint'], p0 + [0, H, 0], p0 + [0, H + Ht, 0], .12, .12, BLANC[0]); poutre(B['peint'], p0 + [0, H + Ht, 0], p1 + [0, H + Ht, 0], .16, .18, BLANC[0])
        if not dp:
            poutre(B['peint'], p0 + [0, H + .35, 0], p1 + [0, H + .35, 0], .10, .5, ROUGEP[0]); V = [p0 + [0, H + .6, 0], p1 + [0, H + .6, 0], p1 + [0, H + Ht, 0], p0 + [0, H + Ht, 0]]; B['verre'].ajouter(V, [(0, 1, 2), (0, 2, 3)], np.tile([math.cos(m), 0, math.sin(m)], (4, 1)), lin('#bfe6ea')); B.mur((np.linalg.norm(p1 - p0), Ht, .14), (p0 + p1) / 2 + [0, H + Ht / 2, 0], ry(math.pi / 2 - m))
            poutre(B['peint'], p0 * 1 + [0, H + 1.6, 0], p1 + [0, H + 1.6, 0], .05, .05, BLANC[0])
    tour(B['metal'], [(ai + .5, H + Ht - .02), (ai + .55, H + Ht + .10), (ai + .1, H + Ht + .35), (1.75, H + Ht + 1.0), (1.05, H + Ht + 1.55), (.42, H + Ht + 1.85), (.30, H + Ht + 2.05), (.30, H + Ht + 2.3), (.36, H + Ht + 2.4), (.12, H + Ht + 2.65), (.05, H + Ht + 3.6), (0, H + Ht + 3.65)], [CUIVRE * .8, CUIVRE, CUIVRE * 1.1, CUIVRE, CUIVRE * 1.1, CUIVRE * .9, LAITON, LAITON, LAITON, LAITON, LAITON, LAITON], 20, plat=False); tour(B['metal'], [(ai + .5, H + Ht), (0, H + Ht + .5)][::-1], CUIVRE * .35, 16)
    tour(B['metal'], [(.55, H + .1), (.42, H + .3), (.36, H + 1.0), (.5, H + 1.1), (.5, H + 1.18), (0, H + 1.2)], LAITON * .8, 14); B.rep['lentille'] = (0, H + 1.9, 0); B.lampe((0, H + 1.9, 0), 1.2); B.rep['galerie'] = (math.cos(AP) * 3.1, H + .1, math.sin(AP) * 3.1); B.mur((.9, 2.2, .9), (0, H + 1.1, 0))
    return B
A0 = math.pi / 2 + .9; AP = math.pi * .30; FEN = [(-.4, 3.3), (2.6, 6.2), (-1.3, 9.0), (1.3, 11.4)]
def lentille():
    """optique tournante : deux grosses lentilles à gradins dos à dos"""
    B = Bati(); m = B['metal']
    for s in (-1, 1):
        for k, (r, e) in enumerate(((.18, .30), (.32, .26), (.46, .21), (.58, .15))): tour(B['lumiere'], [(max(r - .13, 0), e), (r, e - .05), (r, .05)][::-1], lin('#fff0c4'), 16, (0, 0, 0), rx(s * math.pi / 2))
        tour(m, [(.60, .02), (.66, .02), (.66, .20), (.60, .20)], LAITON, 18, (0, 0, 0), rx(s * math.pi / 2))
    for a in range(4): t = a * math.pi / 2; poutre(m, (.62 * math.cos(t), .62 * math.sin(t) - .0, 0), (.62 * math.cos(t) * .2, -.72, 0), .05, .05, LAITON) if a != 1 else None
    tour(m, [(.42, -.74), (.44, -.68), (.1, -.62)], LAITON, 14); return B

def maison_anselme():
    """maison de pierre au toit bleu, coupole d'observation et appentis d'atelier"""
    B = Bati(); X, Z, Y0, H = 3.0, 2.6, .25, 2.7; M = B['bois']; YE = Y0 + H; YF = YE + 2.2; TB = [lin(c) for c in ('#3f6f96', '#4a7ea6', '#345f84', '#5a8bae')]
    tr = [(X - .68, .4, X + .68, 3.1), (.55, 1.3, 1.55, 2.6), (2 * X - 1.55, 1.3, 2 * X - .55, 2.6)]
    for (o, d, L) in (((-X, -.6, Z), (1, 0, 0), 2 * X), ((X, -.6, Z), (0, 0, -1), 2 * Z), ((X, -.6, -Z), (-1, 0, 0), 2 * X), ((-X, -.6, -Z), (0, 0, 1), 2 * Z)): moellons(B['pierre'], np.array(o, float), d, L, H + .85, .35, (.8, .5), BLANC[:2] + PIERRE[:1] + [lin('#cfc3aa')], trous=tr if d == (1, 0, 0) else ()); dd = norm(d); nn = np.cross(dd, [0, 1, 0]); boite(B['pierre'], (L, H + .6, .1), np.array(o, float) + dd * L / 2 - nn * .28 + [0, H / 2 + .3, 0], np.stack([dd, [0, 1, 0], nn], 1), PIERRE[2] * .5, b=.01)
    f = lambda v: (max(0, v * Z / (YF - YE)), 2 * Z - max(0, v * Z / (YF - YE)))
    for s in (-1, 1): bardage(M, (s * X, YE, s * Z), (0, 0, -s), 2 * Z, YF - YE, [], .3, .08, SARCELLE, f)
    for s in (-1, 1): toit(M, (-X - .6, YE - .42, s * (Z + .5)), (X + .6, YE - .42, s * (Z + .5)), (-X - .7, YF + .14, s * .02), (X + .7, YF + .14, s * .02), TB, .48, (.32, .56), .06, .12)
    for i in range(5): lame(M, (-2.9 + 1.45 * i, YF + .18, 0), rx(-math.pi / 2), (1.5, .32, .08), teinte(POUTRE, .2))
    for z in (-Z, Z): poutre(M, (-X - .2, YE, z), (X + .2, YE, z), .24, .24, teinte(POUTRE), ref=(0, 0, 1))
    porte(B, (0, Y0, Z + .06), (1, 0, 0), 1.1, 2.1, col=ROUGE); [fenetre(B, (s * 1.95, Y0 + 1.45, Z + .06), (1, 0, 0), .9, 1.0, volets=JAUNE) for s in (-1, 1)]; [fenetre(B, (s * (X + .04), Y0 + 1.45, 0), (0, 0, -s), 1.0, 1.0, volets=SARCELLE) for s in (-1,)]
    # coupole d'observation ouverte
    o = np.array([1.2, YF - .55, -.9]); tour(M, [(1.05, -1.0), (1.05, .5)], teinte(BOIS), 14, o, plat=True); tour(B['metal'], [(1.15, .48), (1.18, .60), (1.05, 1.0), (.75, 1.38), (.35, 1.6), (0, 1.66)], [CUIVRE, CUIVRE, CUIVRE * 1.1, CUIVRE * .95, CUIVRE * 1.05, CUIVRE], 16, o); d = norm(np.array([.35, .75, -.6])); tour(B['metal'], [(.17, 0), (.17, 1.2), (.21, 1.2), (.21, 1.5), (.15, 1.5), (0, 1.42)], [LAITON] * 6, 12, o + [0, .9, 0], base(d)); tour(B['uni'], [(.22, -.1), (.55, .1)], lin('#1c2430'), 12, o + [0, .9, 0] + d * .45, base(d))
    # atelier à droite : appentis, établi, engrenages
    x0 = X + .15; 
    for z in (-1.9, 1.9): poutre(M, (x0 + 3.1, -.3, z), (x0 + 3.05, 2.35, z), .18, .18, teinte(POUTRE), ref=(0, 0, 1)); poutre(M, (x0 - .1, 2.95, z), (x0 + 3.35, 2.32, z), .16, .16, teinte(POUTRE), ref=(0, 0, 1)); B.mur((.2, 2.4, .2), (x0 + 3.08, 1.1, z))
    toit(M, (x0 + 3.6, 2.28, 2.35), (x0 + 3.6, 2.28, -2.35), (x0 - .1, 3.12, 2.35), (x0 - .1, 3.12, -2.35), TB, .5, (.32, .56), .06, .05)
    boite(M, (2.5, .10, .85), (x0 + 1.55, .92, -1.35), ID, teinte(BOIS), b=.03); [poutre(M, (x0 + 1.55 + sx * 1.1, 0, -1.35 + sz * .32), (x0 + 1.55 + sx * 1.12, .9, -1.35 + sz * .32), .11, .11, teinte(POUTRE)) for sx in (-1, 1) for sz in (-1, 1)]; B.mur((2.5, 1, .85), (x0 + 1.55, .5, -1.35)); lame(M, (x0 + 1.55, 1.85, -1.82), ID, (2.9, 1.5, .06), teinte(BOIS)); B.mur((2.9, 2.4, .12), (x0 + 1.5, 1.2, -1.85))
    for k, (x, y, r, c) in enumerate(((.55, 1.7, .30, LAITON), (1.05, 2.02, .22, FER * 1.6), (1.42, 1.66, .26, LAITON * .8), (2.35, 1.75, .36, LAITON), (1.95, 2.2, .16, FER * 1.7))): engrenage(B, (x0 + x, y, -1.76), r, c, k)
    for k, (x, z) in enumerate(((.7, -1.25), (1.35, -1.45), (2.3, -1.3))): engrenage(B, (x0 + x, .99, z), .13 + .03 * k, [LAITON, FER * 1.6, LAITON * .8][k], k, rx(-math.pi / 2))
    tour(B['metal'], [(.05, 0), (.05, .32), (.07, .32), (.07, .36), (.045, .42), (.0, .42)], LAITON, 10, (x0 + 1.75, 1.08, -1.25), rz(.9)); boite(B['uni'], (.42, .015, .30), (x0 + 2.0, .985, -1.15), ry(.3), CREME[1], b=.002); boite(B['uni'], (.38, .015, .28), (x0 + 1.05, .985, -1.1), ry(-.2), lin('#9fc0cf'), b=.002); lanterne(B, (x0 + 1.5, 2.55, -.4), 1.1, 1.1); lanterne(B, (-.95, Y0 + 2.35, Z + .40), 1., .8)
    caisse(B, .7, (x0 + 2.75, 0, .7), ry(.3)); B.mur((.7, .6, .7), (x0 + 2.75, .3, .7)); tonneau(B, .33, .85, (x0 + .5, 0, 1.6)); B.mur((.6, .85, .6), (x0 + .5, .4, 1.6)); B.rep['etabli'] = (x0 + 1.5, 0, -.3)
    B.mur((2 * X + .3, 6, 2 * Z + .3), (0, 2, 0)); B.rampe((0, Y0, Z + .2), (0, -.1, Z + 1.2), 2.0); boite(B['pierre'], (1.7, .2, .7), (0, Y0 - .12, Z + .5), ID, PIERRE[0], b=.05)
    # mât d'éolienne
    poutre(M, (-X - .7, -.5, -1.2), (-X - .7, 6.6, -1.2), .24, .24, teinte(POUTRE), ref=(0, 0, 1), fuseau=.6); B.mur((.3, 6, .3), (-X - .7, 3, -1.2)); B.rep['eolienne'] = (-X - .7, 6.7, -1.2); return B
def engrenage(B, c, r, col, k=0, R=ID):
    n = max(8, int(r * 44)); e = .035; c = np.asarray(c, float); tour(B['metal'], [(r * .62, -e / 2), (r * .92, -e / 2), (r * .92, e / 2), (r * .62, e / 2), (r * .62, -e / 2)], col, n, c, np.asarray(R) @ rx(math.pi / 2)); tour(B['metal'], [(0, -e * .7), (r * .2, -e * .7), (r * .2, e * .7), (0, e * .7)], col * .8, 10, c, np.asarray(R) @ rx(math.pi / 2))
    for i in range(n): a = (i + .3 * k) / n * 2 * math.pi; boite(B['metal'], (r * .22, r * 3.0 / n, e), c + R @ np.array([math.cos(a) * r * .98, math.sin(a) * r * .98, 0]), R @ rz(a), col, b=.004)
    for i in range(4): a = i * math.pi / 2 + k; boite(B['metal'], (r * .5, r * .12, e * .7), c + R @ np.array([math.cos(a) * r * .4, math.sin(a) * r * .4, 0]), R @ rz(a), col, b=.004)
def helice():
    B = Bati(); m = B['metal']; tour(m, [(0, -.1), (.16, -.08), (.16, .12), (.06, .26), (0, .28)], LAITON, 12, (0, 0, 0), rx(math.pi / 2))
    for k in range(6): a = k * math.pi / 3; R = rz(a); lame(B['bois'], R @ np.array([.85, 0, .05]), R @ rx(.35), (1.25, .30, .03), teinte([SARCELLE, CREME, ROUGE][k % 3])); poutre(B['bois'], R @ np.array([.1, 0, .04]), R @ np.array([1.4, 0, .04]), .05, .05, teinte(POUTRE))
    return B
def telescope():
    """lunette d'observation sur trépied"""
    B = Bati(); d = norm(np.array([0, .42, 1.])); o = np.array([0, 1.42, 0]); R = base(d); tour(B['metal'], [(.05, -.75), (.07, -.75), (.07, -.5), (.055, -.5), (.055, -.15), (.09, -.12), (.09, .75), (.12, .78), (.12, .95), (.095, .95), (0, .88)], [LAITON] * 5 + [LAITON * .8] * 2 + [LAITON] * 4, 14, o, R); [tour(B['uni'], [(.092, y), (.095, y + .02), (.092, y + .05)], SOMBRE * .5, 14, o, R) for y in (.05, .5)]
    for k in range(3): a = k * 2.094 + .5; poutre(B['bois'], (math.cos(a) * .62, 0, math.sin(a) * .62), (math.cos(a) * .06, 1.34, math.sin(a) * .06), .06, .06, teinte(POUTRE))
    tour(B['metal'], [(.09, 1.28), (.09, 1.36), (0, 1.4)], LAITON, 10); B.mur((.6, 1.4, .6), (0, .7, 0)); return B

# ------------------------------------------------------------------ bateaux
def bordages(M, forme, nz, nb, cols, ep, t0=-1., t1=1., trou=None, dedans=True, chev=1.12):
    """coque à clins : forme(t, a) → point (a : 0 quille, 1 plat-bord)"""
    for s in (-1, 1):
        for k in range(nb):
            c = cols(k); seg = []
            for i in range(nz):
                if trou and trou(s, k, i): continue
                ta, tb = t0 + (t1 - t0) * i / nz, t0 + (t1 - t0) * (i + 1) / nz; P, N_, C = [], [], []
                for t in (ta, tb):
                    p0, p1 = np.array(forme(t, k / nb)), np.array(forme(t, min((k + chev) / nb, 1.0))); e = 1e-2; dt = np.array(forme(min(t + e, 1), (k + .5) / nb)) - np.array(forme(max(t - e, -1), (k + .5) / nb)); n = norm(np.cross(dt, p1 - p0) + 1e-9); n = n if n[0] >= 0 else -n; f = np.array([s, 1, 1]); p0, p1, n = p0 * f, p1 * f, n * f
                    P += [p0 + n * ep * .3, p1 + n * ep * 1.0, p1 + n * ep * 1.35 - (p1 - p0) * .06, p1 - n * ep * .1, p0 - n * ep * .2]; N_ += [n, n, norm(n + norm(p1 - p0)), norm(p1 - p0), -n]; C += [c * .75, c, np.minimum(c * 1.4, 1), c * .8, c * .75]
                P, N_, C = np.array(P), np.array(N_), np.array(C); fs = []
                for a, b, nq in ((0, 1, 0), (1, 2, 2), (2, 3, 3), (3, 4, 4), (4, 0, 4)):
                    if (a, b) == (4, 0): continue
                    q = [a, b, b + 5, a + 5]; m = np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]]); nm = N_[nq] if (a, b) != (3, 4) else N_[4]; fs += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if np.dot(m, nm) > 0 else [(q[0], q[2], q[1]), (q[0], q[3], q[2])]
                V, F, _ = P, np.array(fs), None; idx = F.ravel(); nn = N_[idx].copy(); fc = np.arange(len(idx)).reshape(-1, 3); 
                for g in range(len(F)): 
                    if g // 2 == 3: nn[g * 3:g * 3 + 3] = N_[4] if F[g][0] < 5 else N_[9]
                L = np.linalg.norm(P[5] - P[0]); fil = np.c_[(idx % 5) * .06 + k * 3.7, (idx // 5) * L + i * L]; M.ajouter(P[idx], fc, nn, C[idx], 1., fil)

def f_barque(t, a):
    L = 2.35; w = .86 * (1 - max(0, t) ** 2.4) ** .72 * (1 - .16 * max(0, -t) ** 2); h = .56 + .26 * max(t, 0) ** 2 + .10 * max(-t, 0) ** 2; an = a * math.pi / 2; k = .12 * max(t, 0) ** 3
    return np.array([w * math.sin(an) ** .62, -.30 + k + (h + .22 - k) * (1 - math.cos(an)) ** .80, t * L + .22 * t * a * (t > 0)])
def barque():
    """petite barque à voile ; flottaison à y = 0, avant vers +z"""
    B = Bati(); M = B['bois']; F = f_barque; bordages(M, F, 12, 7, lambda k: teinte([lin('#8b6a49'), lin('#7d5d40')]) if k < 4 else teinte(SARCELLE if k < 6 else JAUNE, .05), .035)
    pl = [F(-1 + 2 * i / 14, 1.) for i in range(15)]
    for s in (-1, 1): [poutre(M, p * [s, 1, 1] + [0, .02, 0], q * [s, 1, 1] + [0, .02, 0], .10, .07, teinte(POUTRE) * 1.25) for p, q in zip(pl, pl[1:])]
    tq = np.linspace(-1, 1, 11); [poutre(M, F(a, 0) - [0, .05, 0], F(b, 0) - [0, .05, 0], .09, .14, teinte(POUTRE), ref=(1, 0, 0)) for a, b in zip(tq, tq[1:])]; e1, e0 = F(1, 1), F(1, 0); poutre(M, e0 - [0, .05, .02], e1 + [0, .22, .06], .11, .13, teinte(POUTRE), ref=(1, 0, 0))
    # tableau arrière
    q = [F(-1, a) for a in np.linspace(0, 1, 7)]; P = np.array([[p[0], p[1], p[2] - .02] for p in q] + [[-p[0], p[1], p[2] - .02] for p in q[::-1]]); c0 = P.mean(0); V = np.vstack([[c0], P]); fa = [(0, i, i + 1) for i in range(1, len(P))] + [(0, len(P), 1)]; [M.ajouter(V + [0, 0, dz], fa if dz > -.03 else [f[::-1] for f in fa], np.tile([0, 0, 1. if dz > -.03 else -1.], (len(V), 1)), teinte(JAUNE if dz < -.03 else BOIS, .05)) for dz in (.03, -.05)]; poutre(M, q[-1] + [.02, .02, -.02], q[-1] * [-1, 1, 1] + [-.02, .02, -.02], .10, .09, teinte(POUTRE), ref=(0, 0, 1))
    # membrures, fond, bancs
    for t in np.linspace(-.8, .75, 7):
        ch = [F(t, a) * [s, 1, 1] for s, as_ in ((-1, np.linspace(.95, .1, 5)), (1, np.linspace(.1, .95, 5))) for a in as_]; tube(M, np.array(ch) * [.95, 1, 1] + [0, .03, 0], .035, teinte(POUTRE), 5)
    for i in range(5): x = (i - 2) * .20; lame(M, (x, -.115 + .02 * abs(i - 2), -.15), np.stack([[0, 0, 1], [1, 0, 0], [0, 1, 0]], 1), (3.0, .19, .035), teinte(BOIS, .1))
    for t, l in ((-.72, .42), (.02, .30)): w = F(t, .72)[0]; lame(M, (0, .20, t * 2.35), rx(-math.pi / 2), (2 * w + .06, l, .055), teinte(BOIS)); B.col.fusion(Maille())
    lame(M, (0, .22, 1.35), rx(-math.pi / 2), (1.18, .55, .05), teinte(BOIS))
    # mât, bôme (la voile et la bôme tournent : objets séparés)
    poutre(M, (0, -.2, .85), (0, 4.3, .80), .115, .115, teinte([lin('#b08a5c')]), ref=(0, 0, 1), fuseau=.65); boule(B['metal'], .06, (0, 4.32, .80), LAITON, 8, 6); tour(M, [(.09, 0), (.12, .03), (.09, .08)], CORDE, 9, (0, .28, .85))
    for s in (-1, 1): corde(M, (0, 4.05, .8), F(-.02, 1) * [s, 1, 1], .011, .02)
    corde(M, (0, 4.1, .8), e1 + [0, .15, .02], .011, .02); lanterne(B, (0, 1.12, -2.36), .9, 1.); poutre(M, (0, .5, -2.30), (0, 1.16, -2.38), .05, .05, teinte(POUTRE), ref=(0, 0, 1))
    # rames, corde lovée, seau
    for s in (-1, 1): poutre(M, (s * .50, .18, -1.3), (s * .42, .26, 1.2), .045, .045, teinte(BOIS)); lame(M, (s * .41, .27, 1.42), ry(math.pi / 2 + s * .03) @ rx(1.2), (.5, .15, .03), teinte(ROUGE))
    [tour(M, [(.13 - .008 * k, .02 + k * .035), (.16 - .008 * k, .037 + k * .035), (.13 - .008 * k, .055 + k * .035), (.09, .037 + k * .035)], CORDE * (.9 + .05 * k), 12, (-.34, -.10, -.75)) for k in range(3)]; tour(M, [(0, 0), (.11, 0), (.14, .22), (.12, .22), (.10, .04), (0, .04)], teinte(BOIS), 9, (.36, -.10, -.85))
    B.rep['mat'] = (0, .85, .80); B.rep['barre'] = (0, .42, -2.36); B.rep['assise'] = (0, .24, -1.62); B.rep['pompe'] = (.30, -.09, .42); return B
def voile():
    """voile au tiers, creusée ; pivote au mât (origine au vit-de-mulet), bôme vers -z ; uv.x : creux"""
    B = Bati(); M = B['bois']; L = 2.65; poutre(M, (0, 0, .15), (0, .05, -L), .07, .07, teinte([lin('#b08a5c')])); poutre(M, (0, 2.05, .30), (0, 3.05, -1.75), .06, .06, teinte([lin('#b08a5c')])); return B
def toile_voile():
    n, m = 14, 12; P, F, C, U = [], [], [], []; A, Bb, Ha, Hb = np.array([0, .08, .02]), np.array([0, .10, -2.55]), np.array([0, 2.05, .28]), np.array([0, 2.98, -1.68])
    for i in range(n + 1):
        for j in range(m + 1):
            u, v = i / n, j / m; p = (A * (1 - u) + Bb * u) * (1 - v) + (Ha * (1 - u) + Hb * u) * v; P.append(p); cr = math.sin(math.pi * u) ** .8 * math.sin(math.pi * (.08 + .86 * v)); U.append((cr, v)); lai = CREME[1] * (1 - .10 * (i % 3 == 0)); lai = ROUGE[1] * (1 - .08 * (j % 2)) if .30 < v < .47 or .62 < v < .70 else lai; C.append(lai)
    for i in range(n):
        for j in range(m): a = i * (m + 1) + j; F += [(a, a + 1, a + m + 1), (a + 1, a + m + 2, a + m + 1)]
    t = Maille(); t.ajouter(P, F, np.tile([1., 0, 0], (len(P), 1)), np.array(C), 1., np.array(U)); return t
def safran():
    B = Bati(); lame(B['bois'], (0, -.32, -.10), ry(math.pi / 2) @ rz(math.pi / 2), (1.0, .30, .05), teinte(BOIS)); poutre(B['bois'], (0, .20, -.05), (0, .30, .85), .055, .055, teinte([lin('#b08a5c')])); return B
def pompe():
    """pompe à air du scaphandre : deux cylindres et un balancier (tuyau ajouté par le jeu)"""
    B = Bati(); boite(B['bois'], (.42, .10, .30), (0, .05, 0), ID, teinte(POUTRE), b=.02); [tour(B['metal'], [(.075, .1), (.08, .13), (.075, .36), (.085, .38), (.03, .40), (.02, .52)], LAITON, 12, (s * .11, 0, 0)) for s in (-1, 1)]; poutre(B['metal'], (-.30, .54, 0), (.30, .50, 0), .035, .035, FER * 1.5, ref=(0, 0, 1)); boite(B['metal'], (.04, .5, .05), (0, .32, 0), ID, FER * 1.5, b=.01); tour(B['metal'], [(.05, .12), (.055, .15), (.0, .17)], LAITON * .7, 10, (0, 0, .15), rx(1.2)); return B

def epave():
    """galion échoué, éventré ; origine au niveau de la quille, long de 20 m"""
    B = Bati(); M = B['bois']; L = 10.
    def f(t, a): w = 3.1 * (1 - max(0, t) ** 2.6) ** .7 * (1 - .22 * max(0, -t) ** 2); h = 4.3 + 1.6 * max(t, 0) ** 2 + 2.2 * max(-t - .2, 0) ** 1.5 * 1.6; an = a * math.pi / 2; return np.array([w * math.sin(an) ** .6 * (1 - .10 * max(0, a - .75) * 4 * .25), h * (1 - math.cos(an)) ** .72, t * L + .9 * t * a * (t > 0)])
    r = np.random.default_rng(8); cas = r.random((2, 13, 16)); tr = lambda s, k, i: cas[(s + 1) // 2, k, i] < (.10 + .55 * lisse(6, 12, k) + (.95 if (s > 0 and 5 < i < 10 and k > 2) else 0)); gris = [lin('#6d6a5c'), lin('#5b5a4e'), lin('#7a7462'), lin('#4f5a50')]; bordages(M, f, 16, 13, lambda k: teinte(gris, .16), .09, trou=tr)
    for t in np.linspace(-.92, .86, 12): 
        for s in (-1, 1): h = .96 if r.random() > .35 else .55 + .3 * r.random(); tube(M, [f(t, a) * [s * .96, 1, 1] + [0, .1, 0] for a in np.linspace(.05, h, 8)], .14, teinte(gris) * .8, 6)
    q = np.linspace(-1, 1, 13); [poutre(M, f(a, 0) - [0, .15, 0], f(b, 0) - [0, .15, 0], .34, .42, teinte(gris) * .8, ref=(1, 0, 0)) for a, b in zip(q, q[1:])]; poutre(M, f(1, 0) - [0, .1, 0], f(1, 1) + [0, .9, .5], .36, .42, teinte(gris) * .8, ref=(1, 0, 0)); poutre(M, f(1, .95) + [0, .3, -.4], f(1, 1) + [0, 2.2, 4.0], .24, .24, teinte(gris))
    for i in range(16):
        z = -7.5 + i * .9; w = f(z / L, .62)[0] * .97
        if r.random() < .30: continue
        lame(M, (0, 2.5, z), rx(-math.pi / 2) @ rz((r.random() - .5) * .08), (2 * w, .84, .10), teinte(gris, .15)); B.mur((2 * w, .2, .9), (0, 2.45, z))
    poutre(M, (0, .2, 1.2), (.5, 11.0, .4), .50, .50, teinte(gris), ref=(0, 0, 1), fuseau=.7); poutre(M, (-2.6, 8.1, .8), (3.0, 7.4, .3), .22, .22, teinte(gris), ref=(0, 0, 1)); poutre(M, (0, 2.4, -5.0), (-3.2, 5.6, -6.6), .42, .42, teinte(gris), ref=(0, 0, 1), fuseau=.8)
    P, F, C = [], [], []  # lambeau de voile
    for i in range(9):
        for j in range(7): u, v = i / 8, j / 6; P.append((-2.3 + 4.6 * u, 7.95 - .6 * u - v * (2.6 + 1.2 * math.sin(i * 2.3)) , .62 + .35 * math.sin(u * 5 + v * 2) * v)); C.append(lin('#8d8670') * (1 - .2 * v))
    for i in range(8):
        for j in range(6): a = i * 7 + j; F += [] if (i * 7 + j * 3) % 11 == 0 else [(a, a + 1, a + 7), (a + 1, a + 8, a + 7)]
    B['tissu'].ajouter(P, F, None, np.array(C))
    for (x, z) in ((-1.2, -3.0), (1.0, -5.2)): tonneau(B, .45, 1.1, (x, 2.6, z), rz(1.4), col=gris)
    # coffre ouvert plein d'or, au fond
    o = np.array([-.6, .55, -1.6]); boite(M, (1.0, .5, .62), o + [0, .25, 0], ry(.4), teinte(POUTRE), b=.04); boite(M, (1.0, .30, .62), o + [-.05, .72, -.36], ry(.4) @ rx(-1.1), teinte(POUTRE), b=.08); boule(B['metal'], (.44, .14, .25), o + [0, .52, 0], lin('#f2c24a'), 12, 6, R=ry(.4), bosse=.3, f=9); [boite(B['metal'], (.10, .54, .66), o + ry(.4) @ np.array([s * .36, .25, 0]), ry(.4), LAITON, b=.02) for s in (-1, 1)]
    for s in (-1, 1):
        for k in range(8): z = -8.5 + k * 2.2; w = f(z / L, .5)[0]; B.mur((.4, 4.0, 2.3), (s * w * 1.0, 2.4, z)) if not (s > 0 and -2 < z < 3) else None
    return B

def menhir(k):
    S = Sculpture(); r = np.random.default_rng(20 + k); h, w, e = [(3.5, 1.25, .75), (2.7, 1.45, .8), (4.2, 1.1, .8)][k]; g = lin('#8e9288')
    S.pave((0, h * .30, 0), (w, h * 1.1, e), .16, g, .1, rz(.03)).pave((.04, h * .75, 0), (w * .82, h * .55, e * .9), .16, g * 1.06, .15, rz(-.05)).oeuf((-.05, h * 1.02, 0), (w * .40, h * .14, e * .42), g * 1.12, .2)
    # fougère gravée sur la face
    z = e * .5; S.cone((0, h * .28, z), (0, h * .80, z * .93), .028, .02, g * .5, .015, '-')
    for i in range(6): 
        y = h * (.36 + .072 * i); l = w * .30 * (1 - i * .11); [S.cone((0, y, z * .99), (s * l, y + l * .62, z * .97), .024, .012, g * .5, .012, '-') for s in (-1, 1)]
    bru = lambda G: (fbm3(G * 1.7 + k * 9, 3) - .5) * .20 + (bruit3(G * 7) - .5) * .02
    M = S.mailler(.055, 2600, bruit=bru, occl=.8); B = Bati(); t = M.tab(); y = t['p'][:, 1]; m = lisse(.55, .72, fbm3(t['p'] * 1.8 + 4) + .22 * lisse(.2, .9, t['n'][:, 1]) - .12 * lisse(0, h, y) + .06)[:, None]; t['c'][:, :3] = t['c'][:, :3] * (1 - m) + lin('#56773a') * m; B['pierre'].fusion(t); B.mur((w, h + .4, e), (0, h / 2, 0)); return B
def autel():
    B = Bati(); boite(B['pierre'], (2.4, .4, 1.5), (0, .78, 0), rz(.02), PIERRE[0], b=.10); [boite(B['pierre'], (.6, 1.1, 1.0), (s * .72, .2, 0), ry(s * .1), PIERRE[2], b=.12) for s in (-1, 1)]; tour(B['pierre'], [(.45, .97), (.42, 1.03), (.34, 1.0), (0, .98)], PIERRE[1], 14); B.mur((2.3, 1, 1.4), (0, .5, 0)); return B

def tremplin():
    """rampe de lancement de Caramel, au bord de la falaise : la tortue attend au bout, la mer est vers +z"""
    B = Bati(); M = B['bois']; n = 15; f = lambda z: .35 + .85 * lisse(-3, 3.6, z) ** 1.6
    for i in range(n): z = -3.2 + (i + .5) * 6.6 / n; d = norm(np.array([0, f(z + .05) - f(z - .05), .1])); lame(M, (0, f(z), z), np.stack([[1, 0, 0], -d, np.cross([1, 0, 0], -d)], 1) @ rz((RV.random() - .5) * .04), (2.6, 6.6 / n * .96, .09), teinte([BOIS, SARCELLE, BOIS, JAUNE][i % 4] if i > 9 else BOIS, .12)); B.rampe((0, f(z - .22), z - .22), (0, f(z + .22), z + .22), 2.6, .14)
    for s in (-1, 1): [poutre(M, (s * 1.15, f(a) - .16, a), (s * 1.15, f(b) - .16, b), .17, .2, teinte(POUTRE)) for a, b in zip(np.linspace(-3.2, 2.8, 6), np.linspace(-2, 3.4, 6)[0:])]; [poutre(M, (s * 1.22, -1.4, z), (s * 1.12, f(z) - .1, z), .2, .2, teinte(POUTRE), ref=(0, 0, 1)) for z in (-1.2, .9, 2.8)]; poutre(M, (s * 1.15, -.2, .8), (s * 1.12, f(2.7) - .2, 2.7), .13, .13, teinte(POUTRE))
    B.rampe((0, f(-3.2), -3.1), (0, -.15, -4.5), 2.6); 
    for s in (-1, 1): poutre(M, (s * 1.75, -.5, -2.4), (s * 1.8, 4.3, -2.4), .18, .18, teinte(POUTRE), ref=(0, 0, 1)); B.mur((.2, 4, .2), (s * 1.77, 1.8, -2.4)); tonneau(B, .36, .95, (s * 2.2, 0, .2)); B.mur((.65, .95, .65), (s * 2.2, .45, .2))
    B.rep['banniere'] = (0, 3.75, -2.4); poutre(M, (-1.95, 4.15, -2.4), (1.95, 4.2, -2.4), .11, .11, teinte(POUTRE), ref=(0, 0, 1)); B.rep['depart'] = (0, f(2.6) + .05, 2.6); B.rep['joueur'] = (-1.05, f(.6) + .05, 1.4)
    lame(M, (3.0, .95, -1.6), ry(-.5), (1.5, .95, .06), teinte(BOIS)); poutre(M, (3.0, -.4, -1.62), (3.0, 1.4, -1.62), .11, .11, teinte(POUTRE), ref=(0, 0, 1)); B.rep['tableau'] = np.array([3.0, .95, -1.6]) + ry(-.5) @ np.array([0, 0, .04]); lanterne(B, (-1.78, 3.9, -2.05), 1.1); caisse(B, .7, (-2.9, 0, -1.5), ry(.4)); B.mur((.7, .6, .7), (-2.9, .3, -1.5)); return B
def bouee():
    B = Bati(); tour(B['peint'], [(0, -.5), (.42, -.42), (.62, -.05), (.58, .22), (.30, .34), (.12, 1.3), (0, 1.32)], [ROUGE[0], ROUGE[0], ROUGE[0], CREME[1], ROUGE[0], ROUGE[0], ROUGE[0]], 14); return B

if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    liste = {'phare': (phare, 1.), 'lentille': (lentille, .1), 'maison_anselme': (maison_anselme, 1.2), 'helice': (helice, .3), 'telescope': (telescope, .4), 'barque': (barque, .6), 'voile': (voile, .2), 'safran': (safran, .2), 'pompe': (pompe, .2), 'epave': (epave, 1.6), 'menhir_0': (lambda: menhir(0), .8), 'menhir_1': (lambda: menhir(1), .8), 'menhir_2': (lambda: menhir(2), .8), 'autel': (autel, .6), 'tremplin': (tremplin, .8), 'bouee': (bouee, .3)}
    def fab(n): f, p = liste[n]; b = f(); b.ombrer(p, .85, 12, n not in ('barque', 'voile', 'safran', 'lentille', 'helice', 'epave', 'bouee')); return b
    with ProcessPoolExecutor(4, mp_context=mp.get_context('fork')) as ex: bats = list(ex.map(fab, liste))
    E = Export(); 
    for n, b in zip(liste, bats): print(n, sum(m.nb() for m in b.m.values())); b.exporter(E, n)
    E.objet('toile', {'voile': toile_voile()}); E.ecrire('cap')
