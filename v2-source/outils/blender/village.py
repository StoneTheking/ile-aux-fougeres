"""Le village : taverne du Kraken Assoiffé, maisons, puits, vigie, ponton, pont et accessoires."""
import sys; from charpente import *
from scipy.interpolate import CubicSpline
INT = [lin(c) for c in ('#a58560', '#b3946d', '#987753')]; OR = lin('#e0ad4e'); PEAU_K = lin('#5c4a86'); PEAU_K2 = lin('#c98fb0')

def tentacule(M, pts, r0, r1, col=PEAU_K, dessous=PEAU_K2, n=10, seg=26, vent=None, ventouses=True):
    """tentacule sculpté : tube effilé et ventouses du côté intérieur"""
    pts = np.asarray(pts, float); q = np.linspace(0, 1, seg); ch = CubicSpline(np.linspace(0, 1, len(pts)), pts)(q); rr = r0 + (r1 - r0) * q ** .85; T = norm(np.gradient(ch, axis=0)); cv = np.gradient(T, axis=0); vent = np.asarray(vent, float) if vent is not None else None; P, N_, C, A = [], [], [], []
    for i in range(seg):
        d = vent if vent is not None else norm(cv[i] + 1e-6); d = norm(d - T[i] * np.dot(d, T[i])); e = np.cross(T[i], d); a = np.arange(n) / n * 2 * np.pi; D = np.cos(a)[:, None] * d + np.sin(a)[:, None] * e; f = .82 + .18 * np.abs(np.sin(a)); k = lisse(.35, .85, np.cos(a))[:, None]; P.append(ch[i] + D * (rr[i] * f)[:, None]); N_.append(D); C.append(col * (1 + .25 * np.sin(i * 1.7)) * (1 - k) + dessous * k); A.append(np.ones(n))
        if ventouses and 1 < i < seg - 2:
            for s in (-1, 1): p = ch[i] + d * rr[i] * .84 + e * s * rr[i] * .42 * (1 if i % 2 else .8); R = base(d, (0, 0, 1)); tour(M, [(rr[i] * .28, -.01), (rr[i] * .24, rr[i] * .14), (0, rr[i] * .05)], [dessous * 1.1, dessous * 1.25, dessous * .5], 6, p, R)
    F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + k) for i in range(seg - 1) for k in range(n)] + [(i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(seg - 1) for k in range(n)]; P = np.vstack(P); N_ = np.vstack(N_); F = np.array(F)
    if np.dot(np.cross(P[F[0][1]] - P[F[0][0]], P[F[0][2]] - P[F[0][0]]), N_[F[0][0]]) < 0: F = F[:, ::-1]
    M.ajouter(P, F, normales(P, F), np.vstack(C), 1.); boule(M, rr[-1], ch[-1], col, 6, 5); return ch

def kraken(B, o):
    """enseigne : tête de kraken en bois peint, une chope au bout d'un bras"""
    o = np.asarray(o, float); S = Sculpture(); S.oeuf((0, .55, .05), (.78, .95, .62), PEAU_K, .1).oeuf((0, 1.25, -.02), (.55, .62, .45), PEAU_K * 1.1, .2).oeuf((0, -.10, .28), (.70, .40, .46), PEAU_K, .15)
    for s in (-1, 1):
        S.oeuf((s * .44, .18, .52), (.27, .25, .20), PEAU_K * 1.15, .08).oeuf((s * .44, .32, .60), (.30, .10, .19), PEAU_K * .8, .05, rz(s * .35)); S.oeuf((s * .30, .85, .42), (.10, .06, .05), PEAU_K2, .03).oeuf((s * .14, 1.12, .43), (.07, .05, .05), PEAU_K2, .03).oeuf((s * .46, 1.15, .28), (.08, .06, .05), PEAU_K2, .03)
        for k in range(3): S.cone((s * (.12 + .2 * k), -.32, .42), (s * (.18 + .30 * k), -.72, .34 - .05 * k), .15, .10, PEAU_K, .07)
    m = S.mailler(.042, 3600, lissage=2, occl=.7); B['peint'].fusion(m, ID, o)
    for s in (-1, 1): boule(B['uni'], (.20, .19, .12), o + [s * .44, .17, .62], lin('#f6e7b0'), 12, 8); boule(B['uni'], (.085, .12, .05), o + [s * .43, .16, .725], lin('#1a1420'), 10, 6); boule(B['uni'], .03, o + [s * .43 - .05, .22, .765], lin('#ffffff'), 6, 4)

def banc(B, c, R=ID, L=1.6, col=BOIS):
    c = np.asarray(c, float); lame(B['bois'], c + np.array([0, .44, 0]), R @ rx(-math.pi / 2), (L, .30, .07), teinte(col)); 
    for s in (-1, 1): poutre(B['bois'], c + R @ np.array([s * L * .38, 0, .06]), c + R @ np.array([s * L * .36, .42, 0]), .09, .26, teinte(POUTRE))
def tabouret(B, c, h=.46):
    c = np.asarray(c, float); tour(B['bois'], [(0, h - .06), (.18, h - .06), (.19, h - .02), (.18, h), (0, h)], teinte(BOIS), 10, c)
    for k in range(3): a = k * 2.094 + c[0]; d = np.array([math.cos(a), 0, math.sin(a)]); poutre(B['bois'], c + d * .19, c + d * .11 + [0, h - .04, 0], .05, .05, teinte(POUTRE))
def table_ronde(B, c, r=.62, h=.78):
    c = np.asarray(c, float); tonneau(B, .30, h - .06, c); M = B['bois']; k = 5
    for i in range(k): z = (i - (k - 1) / 2) * 2 * r / k; l = 2 * math.sqrt(max(r * r - z * z * .92, .05)); lame(M, c + [0, h, z], rx(-math.pi / 2), (l, 2 * r / k * .97, .06), teinte(BOIS, .12))
    B.mur((r * 1.5, h, r * 1.5), c + [0, h / 2, 0])
def livre_bouteilles(B, a, b, n, y=0.):
    cols = [lin(c) for c in ('#2f7d5d', '#9a4a22', '#3c5f8f', '#c98b2b', '#7d2f3f', '#d8cfae', '#1f4a3c')]
    for i in range(n): t = (i + .5 + RV.random() * .3) / n; p = np.asarray(a) + (np.asarray(b) - a) * t; bouteille(B['uni'], p + [0, y, (RV.random() - .5) * .08], teinte(cols, .1), .24 + .12 * RV.random(), .035 + .02 * RV.random())

def taverne():
    B = Bati(); X, Z, Y0, YE, YF = 5.2, 6.0, .42, 3.7, 7.6; M = B['bois']; hau = YE - Y0
    # soubassement et plancher
    for (o, d, L) in (((-X, -.8, Z), (1, 0, 0), 2 * X), ((X, -.8, Z), (0, 0, -1), 2 * Z), ((X, -.8, -Z), (-1, 0, 0), 2 * X), ((-X, -.8, -Z), (0, 0, 1), 2 * Z)): moellons(B['pierre'], np.array(o, float) + np.cross(norm(d), [0, 1, 0]) * .12, d, L, 1.25, .4, (.95, .62))
    for i in range(20): z = -Z + (i + .5) * 2 * Z / 20; lame(M, (0, Y0 - .03, z), rx(-math.pi / 2) @ rz((RV.random() - .5) * .006), (2 * X, 2 * Z / 20 * .985, .06), teinte(BOIS[:2], .07) * .92)
    B.mur((2 * X + .3, 1.2, 2 * Z + .3), (0, Y0 - .6, 0))
    # murs : pignon avant ouvert par la grande porte
    f = lambda y: (YF - y) / (YF - YE)
    def pignon(v): y = v + Y0; k = X if y < YE else X * f(y); return X - k, X + k
    pl, ph = 1.05, 2.75
    trous = [(X - pl, 0, X + pl, ph), (X - 3.9, .95, X - 2.3, 2.35), (X + 2.3, .95, X + 3.9, 2.35)]
    for ep, sens in ((.08, 1),): bardage(M, (-X, Y0, Z), (1, 0, 0), 2 * X, YF - Y0, trous, .34, ep, BOIS, pignon); bardage(M, (X, Y0, Z - .10), (-1, 0, 0), 2 * X, YF - Y0, trous, .42, .06, INT, pignon)
    bardage(M, (X, Y0, -Z), (-1, 0, 0), 2 * X, YF - Y0, [], .34, .08, BOIS, pignon); bardage(M, (-X, Y0, -Z + .10), (1, 0, 0), 2 * X, YF - Y0, [], .42, .06, INT, pignon)
    fen = [(2.3, .95, 3.7, 2.35), (8.0, .95, 9.4, 2.35)]
    for s in (-1, 1): o = (s * X, Y0, s * Z); du = (0, 0, -s); bardage(M, o, du, 2 * Z, hau, fen, .34, .08, [SARCELLE, BOIS][s < 0]); t2 = [(2 * Z - b, v0, 2 * Z - a, v1) for a, v0, b, v1 in fen]; bardage(M, (s * (X - .10), Y0, -s * Z), (0, 0, s), 2 * Z, hau, t2, .42, .06, INT)
    # ossature apparente
    for sx in (-1, 1):
        for z in (-Z, -2, 2, Z): poutre(M, (sx * X, -.3, z), (sx * (X - .05), YE + .1, z), .36, .36, teinte(POUTRE), ref=(0, 0, 1)); 
        poutre(M, (sx * X, YE, -Z - .7), (sx * X, YE + .04, Z + .9), .34, .34, teinte(POUTRE))
    for z in (-Z, -2, 2, Z):
        poutre(M, (-X - .3, YE + .02, z), (X + .3, YE - .03, z), .34, .32, teinte(POUTRE), ref=(0, 0, 1))
        for s in (-1, 1): poutre(M, (s * (X + .75), YE - .42, z), (s * -.12, YF + .06, z), .30, .26, teinte(POUTRE), ref=(0, 0, 1))
        if abs(z) < Z: poutre(M, (0, YE, z), (0, YF - .2, z), .24, .24, teinte(POUTRE), ref=(0, 0, 1))
        for s in (-1, 1): poutre(M, (s * X, YE - 1.0, z * .985), (s * (X - 1.1), YE - .05, z * .985), .18, .18, teinte(POUTRE), ref=(0, 0, 1))
    poutre(M, (0, YF - .06, -Z - .9), (0, YF - .02, Z + 1.3), .30, .30, teinte(POUTRE))
    # toit en bardeaux, quelques-uns repeints
    col = BOISG + [lin('#7f6a58'), lin('#8f7f70')] + [lin('#4f7f7a')]
    for s in (-1, 1): e = np.array([s * (X + .85), YE - .58, 0]); g = np.array([s * .02, YF + .16, 0]); z0, z1 = np.array([0, 0, Z + 1.05]), np.array([0, 0, -Z - .85]); toit(B['bois'], e + z0, e + z1, g + z0 + [0, .08, .25], g + z1, col, .60, (.40, .75), .07, .22); B.mur((7.2, .18, 2 * Z + 1.6), (s * 3.0, 5.62, 0), rz(-s * math.atan2(YF - YE + .6, X + .85)))
    for i in range(9): z = -Z - .6 + i * 1.65; lame(M, (0, YF + .25 - .20 * math.sin(math.pi * (i + .5) / 9), z), ry(math.pi / 2) @ rx(-math.pi / 2) @ ry((RV.random() - .5) * .1), (1.72, .40, .08), teinte(POUTRE, .2))
    # collisions des murs
    for s in (-1, 1): B.mur((.36, 3.6, 2 * Z), (s * X, Y0 + 1.7, 0))
    B.mur((2 * X, 7, .32), (0, 3.6, -Z)); [B.mur((X - pl, 3.6, .32), (s * (X + pl) / 2, Y0 + 1.7, Z)) for s in (-1, 1)]; B.mur((2 * X, 4, .32), (0, Y0 + ph + 2.0, Z))
    # porte, fenêtres, oeil-de-boeuf
    for s in (-1, 1):
        porte(B, (s * (pl + .02), Y0, Z + .14), (s, 0, 0), .98, 2.62, (0, 0, 1), ROUGE, None, 0) if False else None
        R = ry(s * -.55); o = np.array([s * (pl + .02), Y0, Z + .16])
        for i in range(4): lame(B['peint'], o + R @ np.array([s * (.12 + i * .245), 1.28, 0]), R @ rz(math.pi / 2), (2.45 + .2 * math.sin(i * .9 + .4), .24, .08), teinte(ROUGE, .12))
        for y in (.4, 2.0): lame(B['metal'], o + R @ np.array([s * .48, y, .055]), R, (.86, .09, .02), FER * 1.3)
        poutre(M, (s * (pl + .10), -.1, Z + .10), (s * (pl + .07), Y0 + ph + .1, Z + .10), .30, .36, teinte(POUTRE), ref=(0, 0, 1))
    poutre(M, (-pl - .5, Y0 + ph + .14, Z + .14), (pl + .5, Y0 + ph + .19, Z + .14), .38, .42, teinte(POUTRE), ref=(0, 0, 1))
    for s in (-1, 1): fenetre(B, (s * 3.1, Y0 + 1.65, Z + .06), (1, 0, 0), 1.35, 1.25, volets=SARCELLE); fenetre(B, (s * 3.1, Y0 + 1.65, Z - .18), (-1, 0, 0), 1.35, 1.25, mat='jour')
    for s in (-1, 1):
        for z in (3.0, -2.7): fenetre(B, (s * (X + .06), Y0 + 1.65, s * z if False else z), (0, 0, -s), 1.2, 1.25, volets=[JAUNE, ROUGE][s < 0]); fenetre(B, (s * (X - .18), Y0 + 1.65, z), (0, 0, s), 1.2, 1.25, mat='jour')
    # perron et auvent en toile à voile
    for i in range(6): lame(M, (0, Y0 - .05, Z + .32 + i * .36), rx(-math.pi / 2), (4.6, .35, .08), teinte(BOIS, .13))
    B.mur((4.6, 1.2, 2.2), (0, Y0 - .62, Z + 1.2)); boite(M, (4.5, .5, 2.1), (0, Y0 - .36, Z + 1.18), ID, SOMBRE)
    for i in range(3): lame(M, (0, Y0 - .10 - i * .15, Z + 2.42 + i * .32), rx(-math.pi / 2), (2.6 + .3 * i, .36, .12), teinte(BOIS, .13))
    B.rampe((0, Y0 + .0, Z + 2.2), (0, -.12, Z + 3.5), 3.0)
    for s in (-1, 1): poutre(M, (s * 2.2, -.4, Z + 2.12), (s * 2.12, 3.35, Z + 2.18), .24, .24, teinte(POUTRE), ref=(0, 0, 1)); B.mur((.26, 3, .26), (s * 2.18, 1.6, Z + 2.15)); poutre(M, (s * 2.12, 3.3, Z + 2.18), (s * 2.15, 3.62, Z), .16, .16, teinte(POUTRE)); lanterne(B, (s * 2.14, 3.02, Z + 2.55), 1.25); poutre(M, (s * 2.13, 3.04, Z + 2.1), (s * 2.13, 3.10, Z + 2.62), .09, .09, teinte(POUTRE))
    P, F, C, na, nb_ = [], [], [], 18, 5
    for i in range(na + 1):
        for j in range(nb_ + 1): u, v = i / na, j / nb_; P.append((-2.55 + 5.1 * u, 3.72 - .42 * v - .20 * math.sin(v * 3.14) * (.6 + .4 * math.cos(u * 12.6)) - .05 * math.sin(u * 25) * v, Z + .1 + 2.55 * v)); C.append((ROUGE[0] if int(u * 8.999) % 2 == 0 else CREME[1]) * (1 - .12 * v))
    for i in range(na):
        for j in range(nb_): a = i * (nb_ + 1) + j; F += [(a, a + 1, a + nb_ + 1), (a + 1, a + nb_ + 2, a + nb_ + 1)]
    B['tissu'].ajouter(P, F, None, np.array(C)); 
    for i in range(9): u = (i + .5) / 9; x = -2.55 + 5.1 * u; w = .28; B['tissu'].ajouter([(x - w, 3.31, Z + 2.65), (x + w, 3.31, Z + 2.65), (x + w * .9, 3.05, Z + 2.68), (x, 2.93, Z + 2.69), (x - w * .9, 3.05, Z + 2.68)], [(0, 4, 1), (1, 4, 2), (2, 4, 3)], np.tile([0, .2, 1.], (5, 1)), (ROUGE[0] if i % 2 == 0 else CREME[1]) * .95)
    # le kraken : tête au pignon, bras enroulés autour du toit et des poteaux
    kraken(B, (0, 4.72, Z + .42)); K = B['peint']
    tentacule(K, [(-.55, 4.45, Z + .55), (-1.6, 4.25, Z + .8), (-2.7, 4.75, Z + .75), (-3.3, 4.15, Z + .75), (-2.8, 3.75, Z + .85)], .24, .06, vent=None)
    tentacule(K, [(.55, 4.45, Z + .55), (1.5, 4.2, Z + .85), (2.35, 4.55, Z + 1.0), (2.75, 5.35, Z + 1.0), (2.35, 5.75, Z + 1.05)], .24, .10)
    tentacule(K, [(-.6, 5.2, Z + .35), (-1.5, 5.7, Z + .75), (-2.35, 6.4, Z + .9), (-1.9, 7.5, Z + .95), (-1.3, 8.35, Z + .8), (-.7, 8.2, Z + .7)], .24, .05)
    tentacule(K, [(.6, 5.3, Z + .3), (1.6, 6.0, Z + .75), (2.3, 6.2, Z + 1.15), (2.6, 6.5, Z + .6), (2.5, 6.9, Z - .3), (3.0, 7.0, Z - 1.1), (3.4, 6.4, Z - 1.6)], .25, .05)
    tentacule(K, [(X + .4, -.2, 1.0), (X + .9, 1.4, .6), (X + .55, 3.0, .2), (X + 1.0, 4.3, -.1), (X - .4, 5.35, .1), (X - 1.6, 6.3, .9), (X - 1.3, 7.2, 1.1)], .34, .06, seg=34)
    # chope géante tenue par le bras droit
    o = np.array([2.22, 5.60, Z + 1.12]); tour(M, [(0, 0), (.34, 0), (.30, .78), (.25, .78), (.24, .66), (0, .66)], [BOIS[1]] * 4 + [CREME[0]] * 2, 12, o, rz(.18)); tour(B['metal'], [(.35, .12), (.36, .16), (.35, .22)], LAITON, 12, o, rz(.18)); tour(B['metal'], [(.325, .56), (.335, .60), (.32, .66)], LAITON, 12, o, rz(.18))
    for k in range(9): a = k * .7; boule(B['uni'], .13 + .04 * (k % 3), o + rz(.18) @ np.array([math.cos(a) * .17, .78 + .05 * (k % 2), math.sin(a) * .17]), lin('#fff4dc'), 7, 5)
    # enseigne
    E0 = np.array([0, Y0 + ph + .46, Z + .44]); lame(B['peint'], E0 + [0, .06, 0], rx(-.08), (3.7, .58, .09), lin('#2c4a4a')); lame(B['peint'], E0 + [0, .06, -.03], rx(-.08), (3.95, .76, .07), OR); B.rep['enseigne'] = E0 + [0, .07, .075]
    # ---- intérieur, objet à part : affiché seulement de près
    D, B = B, Bati(); M = B['bois']
    # plinthes : elles couvrent le haut du soubassement
    for s in (-1, 1):
        for k in range(4): boite(M, (.20, .22, 2 * Z / 4 * .99), (s * (X - .25), Y0 + .08, -Z + (k + .5) * Z / 2), ID, teinte(POUTRE), b=.03)
        boite(M, (X - 1.25, .22, .20), (s * (X + 1.15) / 2, Y0 + .08, Z - .25), ID, teinte(POUTRE), b=.03); boite(M, (X * .99, .22, .20), (s * X / 2, Y0 + .08, -Z + .25), ID, teinte(POUTRE), b=.03)
    # comptoir
    for i in range(9): lame(M, (-3.55 + i * .5, Y0 + .55, -3.35), rz(math.pi / 2), (1.05, .49, .07), teinte(BOIS, .14))
    for i in range(3): lame(M, (.84, Y0 + .55, -3.6 - i * .36), ry(math.pi / 2) @ rz(math.pi / 2), (1.05, .35, .07), teinte(BOIS, .14))
    boite(M, (5.0, .11, .75), (-1.6, Y0 + 1.13, -3.55), rz(.006), teinte(POUTRE) * 1.25, b=.04); boite(M, (.7, .11, 1.0), (.72, Y0 + 1.13, -4.3), ID, teinte(POUTRE) * 1.25, b=.04); B.mur((4.9, 1.2, .6), (-1.6, Y0 + .6, -3.55)); B.mur((.6, 1.2, 1.4), (.72, Y0 + .6, -4.2)); tube(B['metal'], [(-3.9, Y0 + .22, -3.12), (.75, Y0 + .22, -3.12)], .03, LAITON, 7)
    for x in (-3.0, -1.7, -.4): tabouret(B, (x, Y0, -2.7), .72)
    for y, n in ((1.35, 13), (1.95, 12), (2.55, 9)): lame(M, (-1.7, Y0 + y, -Z + .30), rx(-math.pi / 2), (4.6, .36, .06), teinte(POUTRE)); livre_bouteilles(B, (-3.9, Y0 + y + .03, -Z + .3), (.5, Y0 + y + .03, -Z + .3), n)
    for x in (-3.95, -1.7, .55): poutre(M, (x, Y0, -Z + .28), (x, Y0 + 2.9, -Z + .28), .10, .34, teinte(POUTRE), ref=(0, 0, 1))
    for i, x in enumerate((-3.4, -2.6, -1.8)): tonneau(B, .30, .72, (x, Y0 + .36, -Z + .92), rx(-math.pi / 2)) 
    lame(M, (-2.6, Y0 + .05, -Z + .55), rx(-math.pi / 2), (2.6, .7, .08), teinte(POUTRE)); [chope(B, (x, Y0 + 1.19, -3.42 + .1 * math.sin(x * 9))) for x in (-3.3, -2.1, -1.95, .1, .7)]
    lanterne(B, (.75, Y0 + 1.19 + .46, -4.45), 1., .6)
    # scène
    for i in range(5): lame(M, (3.35, Y0 + .36, -5.55 + .33 + i * .66), rx(-math.pi / 2), (3.3, .65, .07), teinte(BOIS, .1) * 1.1)
    for i in range(7): lame(M, (1.93 + i * .47, Y0 + .17, -2.32), rz(math.pi / 2), (.34, .46, .06), teinte(ROUGE, .1)); 
    for i in range(7): lame(M, (1.70, Y0 + .17, -5.35 + i * .47), ry(-math.pi / 2) @ rz(math.pi / 2), (.34, .46, .06), teinte(ROUGE, .1))
    B.mur((3.4, .40, 3.5), (3.4, Y0 + .18, -4.05)); B.rampe((1.72, Y0 + .38, -3.4), (.85, Y0 - .05, -3.4), 1.6) if False else None; lame(M, (1.42, Y0 + .17, -2.95), rx(-math.pi / 2), (.42, .9, .14), teinte(BOIS)); B.rampe((1.75, Y0 + .38, -2.95), (1.05, Y0, -2.95), 1.0)
    P, F, C = [], [], []   # rideau de scène : voile rapiécée
    for i in range(29):
        for j in range(5): u, v = i / 28, j / 4; P.append((1.85 + 3.05 * u, Y0 + 3.15 - 2.7 * v + .12 * math.sin(u * 3.14) * v, -Z + .30 + .09 * math.sin(u * 31) * (.4 + .6 * v))); C.append((ROUGE[0] * (.8 + .3 * math.sin(u * 31 + 1.2))) if 0 < j < 4 else OR * .8)
    for i in range(28):
        for j in range(4): a = i * 5 + j; F += [(a, a + 1, a + 5), (a + 1, a + 6, a + 5)]
    B['tissu'].ajouter(P, F, None, C); poutre(M, (1.75, Y0 + 3.18, -Z + .3), (4.95, Y0 + 3.2, -Z + .3), .09, .09, teinte(POUTRE)); tabouret(B, (3.3, Y0 + .39, -4.1), .5); caisse(B, .6, (4.55, Y0 + .39, -5.0), ry(.3)); B.rep['scene'] = (3.3, Y0 + .39, -4.1); B.rep['comptoir'] = (-1.8, Y0, -4.55)
    # cheminée contre le mur gauche
    moellons(B['pierre'], (-X + .98, Y0, 1.15), (0, 0, -1), 2.3, 2.1, .55, (.6, .42), n=(1, 0, 0), trous=[(.55, -1, 1.75, 1.15)]); moellons(B['pierre'], (-X + .80, Y0 + 2.1, .85), (0, 0, -1), 1.7, 3.2, .5, (.6, .45), n=(1, 0, 0))
    for s in (-1, 1): moellons(B['pierre'], (-X + .15 if s > 0 else -X + .98, Y0, s * 1.15), (s, 0, 0), .85, 2.1, .4, (.5, .42), n=(0, 0, s))
    boite(M, (.62, .20, 2.7), (-X + .85, Y0 + 2.1, 0), rx(.01), teinte(POUTRE), b=.05); boite(B['uni'], (.1, 1.2, 1.3), (-X + .32, Y0 + .6, 0), ID, lin('#1d1512'), b=.01); B.mur((1.0, 6, 2.3), (-X + .5, 3, 0))
    for k in range(3): poutre(M, (-X + .62, Y0 + .12 + .1 * k, -.42 + .1 * k), (-X + .66 + .05 * k, Y0 + .14 + .1 * k, .42 - .12 * k), .15, .15, SOMBRE * .8, k)
    for k in range(7): a = k * 1.3; h = .30 + .28 * abs(math.sin(k * 2.1)); tour(B['braise'], [(0, -.02), (.10, .06), (.085, h * .5), (0, h)], [lin('#ff7a1e'), lin('#ffa032'), lin('#ffc850'), lin('#ffe9a0')], 6, (-X + .62 + .10 * math.cos(a), Y0 + .22, .30 * math.sin(a)))
    B.lampe((-X + 1.1, Y0 + .7, 0), 1.3); bouteille(B['uni'], (-X + .85, Y0 + 2.2, .7), lin('#2f7d5d')); boule(B['uni'], .12, (-X + .85, Y0 + 2.32, -.7), lin('#e9dfc6'), 10, 8)
    # cheminée dehors
    I, B = B, D; M = B['bois']
    moellons(B['pierre'], (-X - .55, -.6, 1.0), (0, 0, -1), 2.0, 6.0, .5, (.75, .5), n=(-1, 0, 0)) if False else None
    for y in range(9): 
        for (dx, dz, w, l) in ((-.33, 0, .34, 1.0), (.33, 0, .34, 1.0), (0, -.36, .5, .32), (0, .36, .5, .32)): boite(B['pierre'], (w * 1.0, .43, l), (-X + .62 + dx, 5.4 + y * .42, dz), ry((RV.random() - .5) * .1), teinte(PIERRE), b=.06)
    for k in range(3): boite(B['pierre'], (1.25 - .1 * k, .14, 1.25 - .1 * k), (-X + .62, 9.15 + .13 * k, 0), ry(.08 * k), teinte(PIERRE), b=.05)
    B.rep['fumee'] = (-X + .62, 9.5, 0)
    # tables
    B = I; M = B['bois']
    for (x, z) in ((-2.4, 2.2), (2.5, .2), (2.7, 3.9), (-3.0, 4.6)):
        table_ronde(B, (x, Y0, z)); a0 = RV.random() * 6
        for k in range(3): a = a0 + k * 2.094; tabouret(B, (x + math.cos(a) * .98, Y0, z + math.sin(a) * .98))
        chope(B, (x + .2, Y0 + .81, z + .1)); chope(B, (x - .25, Y0 + .81, z - .2)); bouteille(B['uni'], (x, Y0 + .81, z + .28), lin('#2f7d5d')); tour(B['uni'], [(0, 0), (.05, 0), (.045, .05), (0, .05)], CREME[0], 8, (x - .05, Y0 + .81, z - .02)); tour(B['braise'], [(0, .05), (.014, .07), (.010, .10), (0, .13)], lin('#ffc850'), 5, (x - .05, Y0 + .81, z - .02))
    # lustre : une roue de gouvernail
    o = np.array([0, 4.15, .9]); tour(M, [(.92, -.05), (1.06, -.05), (1.06, .06), (.92, .06), (.92, -.05)], teinte(POUTRE) * 1.2, 22, o); tour(M, [(0, -.12), (.17, -.12), (.17, .12), (0, .12)], teinte(POUTRE), 10, o)
    for k in range(8): a = k * math.pi / 4; d = np.array([math.cos(a), 0, math.sin(a)]); poutre(M, o + d * .1, o + d * 1.34, .075, .075, teinte(BOIS)); boule(M, (.07, .07, .07), o + d * 1.36, teinte(BOIS), 7, 5)
    for k in range(4): a = k * math.pi / 2 + math.pi / 8 * 1; d = np.array([math.cos(a), 0, math.sin(a)]); lanterne(B, o + d * .98, .9, .0); corde(M, o + d * .98 + [0, .05, 0], o + [0, 1.5, 0], .018)
    B.lampe(o + [0, -.3, 0], 1.9); corde(M, o + [0, 1.45, 0], (0, YF - .2, .9), .03)
    lanterne(B, (3.3, YE - .2, -2.0), 1.0, .9); lanterne(B, (-3.2, YE - .2, 2.0), 1.0, .7)
    B = D; M = B['bois']; B.col.fusion(I.col); I.col = Maille(); B.dedans = I
    # extérieur : tonneaux, caisses, ancre
    for (x, z, e) in ((X + .95, 4.6, 1), (X + 1.0, 3.75, .9), (-X - .85, 4.9, 1)): tonneau(B, .40 * e, 1.02 * e, (x, -.05, z)); B.mur((.7, 1, .7), (x, .5, z))
    tonneau(B, .38, .95, (X + .98, .85, 4.2), rx(math.pi / 2) if False else ry(.4)); caisse(B, .85, (-X - .95, -.05, 3.8), ry(.25)); B.mur((.9, .8, .9), (-X - .95, .35, 3.8)); caisse(B, .6, (-X - .9, .64, 3.85), ry(-.2)); banc(B, (-3.4, 0, Z + .9), ID, 1.9); banc(B, (3.5, 0, Z + .9), ID, 1.9)
    return B

def maison_a():
    """maison coiffée d'une coque de bateau retournée"""
    B = Bati(); X, Z, Y0, H = 2.6, 3.1, .3, 2.7; M = B['bois']
    for (o, d, L) in (((-X, -.7, Z), (1, 0, 0), 2 * X), ((X, -.7, Z), (0, 0, -1), 2 * Z), ((X, -.7, -Z), (-1, 0, 0), 2 * X), ((-X, -.7, -Z), (0, 0, 1), 2 * Z)): moellons(B['pierre'], np.array(o, float) + np.cross(norm(d), [0, 1, 0]) * .12, d, L, 1.02, .35, (.85, .5))
    tr = [(X - .62, 0, X + .62, 2.15)]; bardage(M, (-X, Y0, Z), (1, 0, 0), 2 * X, H, tr, .33, .08, BOIS); bardage(M, (X, Y0, -Z), (-1, 0, 0), 2 * X, H, [], .33, .08, BOIS)
    for s in (-1, 1): bardage(M, (s * X, Y0, s * Z), (0, 0, -s), 2 * Z, H, [], .33, .08, [BOIS, SARCELLE][s > 0])
    for sx in (-1, 1):
        for z in (-Z, Z): poutre(M, (sx * X, -.4, z), (sx * X, Y0 + H + .1, z), .32, .32, teinte(POUTRE), ref=(0, 0, 1))
        poutre(M, (sx * X, Y0 + H, -Z - .3), (sx * X, Y0 + H, Z + .3), .28, .26, teinte(POUTRE))
    for z in (-Z, Z): poutre(M, (-X - .2, Y0 + H, z), (X + .2, Y0 + H + .02, z), .28, .28, teinte(POUTRE), ref=(0, 0, 1))
    # coque : bordages posés sur des couples
    L = 4.9; nz, nb = 11, 9
    def coque(t, a):  # t de -1 (poupe) à 1 (étrave), a de 0 (plat-bord) à 1 (quille)
        w = 3.15 * (1 - .10 * max(0, -t) ** 2 * 2) * (1 - max(0, t) ** 2.6) ** .75 if t > 0 else 3.15 * (1 - .22 * t * t); an = a * math.pi / 2; x = w * math.cos(an) ** .78; y = 2.05 * math.sin(an) ** .92 * (1 - .18 * t * t) + .25 * t * t * (1 - a); return np.array([x, Y0 + H - .12 + y - .28 * (1 - a) ** 2, t * L * (1 + .04 * a)])
    for s in (-1, 1):
        for k in range(nb):
            c = teinte(BOIS + BOISG, .16) if k not in (1, 2) else teinte(JAUNE if k == 1 else SARCELLE, .1); P, F, N_, Co = [], [], [], []
            for i in range(nz + 1):
                t = -1 + 2 * i / nz * .985; a0, a1 = k / nb, (k + 1.10) / nb; p0, p1 = coque(t, a0), coque(t, min(a1, 1.)); p0[0] *= s; p1[0] *= s; n = norm(np.array([s * math.cos((k + .5) / nb * 1.57), math.sin((k + .5) / nb * 1.57), .5 * max(t, 0) ** 2])); e0 = n * .09; P += [p0, p0 + e0, p0 + e0 + (p1 - p0) * .1 + n * .012, p1 + n * .02]; N_ += [-norm(p1 - p0), norm(n - norm(p1 - p0)), n, n]; Co += [c * .6, c * 1.4, c, c * .9]
            for i in range(nz):
                for q in range(3): a = i * 4 + q; F += [(a, a + 1, a + 4), (a + 1, a + 5, a + 4)] if s > 0 else [(a, a + 4, a + 1), (a + 1, a + 4, a + 5)]
            M.ajouter(P, F, np.array(N_), np.clip(np.array(Co), 0, 1))
    for i in range(nz): t0, t1 = -1 + 2 * i / nz * .985, -1 + 2 * (i + 1) / nz * .985; poutre(M, coque(t0, 1) * [0, 1, 1] + [0, .10, 0], coque(t1, 1) * [0, 1, 1] + [0, .10, 0], .26, .30, teinte(POUTRE), ref=(1, 0, 0))
    tab = [coque(-1, a / 6) for a in range(7)]; P = [(p[0], p[1], p[2]) for p in tab] + [(-p[0], p[1], p[2]) for p in tab[::-1]]; P = np.array(P); c0 = P.mean(0); B['bois'].ajouter(np.vstack([[c0], P]), [(0, i + 1, i) for i in range(1, len(P))], np.tile([0, 0, -1.], (len(P) + 1, 1)), BOIS[2]); B['bois'].ajouter(np.vstack([[c0], P]), [(0, i, i + 1) for i in range(1, len(P))], np.tile([0, -.3, 1.], (len(P) + 1, 1)), SOMBRE)
    Pd = [coque(-1 + 2 * i / 10 * .985, 0) for i in range(11)]; P = np.array([q for p in Pd for q in ((p[0], p[1] + .02, p[2]), (-p[0], p[1] + .02, p[2]))]); M.ajouter(P, [f for i in range(10) for f in ((2 * i, 2 * i + 1, 2 * i + 2), (2 * i + 1, 2 * i + 3, 2 * i + 2))], np.tile([0, -1., 0], (len(P), 1)), SOMBRE, .6)
    porte(B, (0, Y0, Z + .06), (1, 0, 0), 1.1, 2.1, col=JAUNE)
    for s in (-1, 1): fenetre(B, (s * 1.65, Y0 + 1.5, Z + .06), (1, 0, 0), .72, .85); fenetre(B, (s * (X + .06), Y0 + 1.45, .1), (0, 0, -s), 1.15, 1.05, volets=[SARCELLE, ROUGE][s > 0])
    for i in range(2): lame(M, (0, Y0 - .06 - .16 * i, Z + .42 + .38 * i), rx(-math.pi / 2), (1.9, .40, .13), teinte(BOIS))
    B.mur((2 * X + .4, 6, 2 * Z + .4), (0, 2.4, 0)); B.mur((5.2, .5, 9), (0, 3.4, 0)); B.rampe((0, Y0, Z + .2), (0, -.1, Z + 1.1), 2.0); lanterne(B, (.95, Y0 + 2.35, Z + .42), 1.); poutre(M, (.95, Y0 + 2.37, Z), (.95, Y0 + 2.41, Z + .5), .08, .08, teinte(POUTRE))
    tonneau(B, .36, .9, (X + .6, -.05, 2.2)); B.mur((.6, .9, .6), (X + .6, .4, 2.2)); boule(B['uni'], (.35, .10, .35), (X + .6, .86, 2.2), lin('#2f6d6a'), 10, 5)
    for k in range(3): poutre(M, (-X - .28, .1, -1 + .8 * k), (-X - .22, 2.4, -.7 + .8 * k), .07, .05, teinte(JAUNE))
    return B

def maison_b():
    """maison haute, étroite, un étage en encorbellement et un balcon"""
    B = Bati(); X, Z, Y0, H1, H2 = 2.35, 2.7, .3, 2.55, 2.4; M = B['bois']; X2, Z2 = 2.85, 3.0; YE = Y0 + H1 + H2; YF = YE + 2.5
    for (o, d, L) in (((-X, -.7, Z), (1, 0, 0), 2 * X), ((X, -.7, Z), (0, 0, -1), 2 * Z), ((X, -.7, -Z), (-1, 0, 0), 2 * X), ((-X, -.7, -Z), (0, 0, 1), 2 * Z)): moellons(B['pierre'], np.array(o, float), d, L, H1 + .95, .35, (.9, .55), trous=[(X - .7, 0, X + .7, 3.0)] if d == (1, 0, 0) else ())
    for (o, d, L) in (((-X, 0, Z), (1, 0, 0), 2 * X), ((X, 0, Z), (0, 0, -1), 2 * Z), ((X, 0, -Z), (-1, 0, 0), 2 * X), ((-X, 0, -Z), (0, 0, 1), 2 * Z)): dd = norm(d); nn = np.cross(dd, [0, 1, 0]); boite(B['pierre'], (L, H1 + .6, .1), np.array(o, float) + dd * L / 2 - nn * .28 + [0, H1 / 2, 0], np.stack([dd, [0, 1, 0], nn], 1), PIERRE[2] * .5, b=.01)
    f = lambda y: (YF - y) / (YF - YE); Yb = Y0 + H1
    def pig(v): y = v + Yb; k = X2 if y < YE else X2 * f(y); return X2 - k, X2 + k
    bardage(M, (-X2, Yb, Z2), (1, 0, 0), 2 * X2, YF - Yb, [(X2 - .55, 0, X2 + .55, 2.05)], .32, .08, CREME, pig); bardage(M, (X2, Yb, -Z2), (-1, 0, 0), 2 * X2, YF - Yb, [], .32, .08, CREME, pig)
    for s in (-1, 1): bardage(M, (s * X2, Yb, s * Z2), (0, 0, -s), 2 * Z2, H2, [], .32, .08, CREME)
    boite(M, (2 * X2 + .1, .24, 2 * Z2 + .1), (0, Yb - .05, 0), ID, SOMBRE, b=.03)
    for sx in (-1, 1):
        for z in (-Z2, Z2): poutre(M, (sx * X2, Yb - .15, z), (sx * X2, YE + .1, z), .28, .28, teinte(POUTRE), ref=(0, 0, 1)); poutre(M, (sx * X, Yb - .9, z * .9), (sx * X2, Yb - .1, z), .16, .16, teinte(POUTRE))
        poutre(M, (sx * X2, YE, -Z2 - .4), (sx * X2, YE, Z2 + .5), .26, .26, teinte(POUTRE)); poutre(M, (sx * X2, Yb, -Z2 - .25), (sx * X2, Yb, Z2 + .25), .26, .26, teinte(POUTRE))
        poutre(M, (sx * X2, Yb + .1, sx * 1.0), (sx * X2 * 1.01, YE - .1, sx * 2.6), .16, .12, teinte(POUTRE), ref=(0, 0, 1))
    for z in (-Z2, Z2):
        for s in (-1, 1): poutre(M, (s * (X2 + .55), YE - .48, z * 1.04), (s * -.1, YF + .06, z * 1.04), .22, .20, teinte(POUTRE), ref=(0, 0, 1))
        poutre(M, (-X2 - .2, YE, z), (X2 + .2, YE, z), .24, .24, teinte(POUTRE), ref=(0, 0, 1))
    for s in (-1, 1): toit(M, (s * (X2 + .62), YE - .52, Z2 + .75), (s * (X2 + .62), YE - .52, -Z2 - .55), (s * .02, YF + .14, Z2 + .95), (s * .02, YF + .10, -Z2 - .6), [lin('#a65a44'), lin('#93503f'), lin('#b56e50'), lin('#7f4a3e')], .52, (.34, .60), .06, .16)
    for i in range(5): lame(M, (0, YF + .20 - .13 * math.sin(math.pi * (i + .5) / 5), -2.7 + i * 1.45), ry(math.pi / 2) @ rx(-math.pi / 2), (1.5, .34, .08), teinte(POUTRE, .2))
    # balcon
    for i in range(4): lame(M, (0, Yb + .10, Z2 + .20 + i * .28), rx(-math.pi / 2), (3.4, .27, .07), teinte(BOIS))
    for x in (-1.6, 0, 1.6): poutre(M, (x, Yb + .1, Z2 + 1.15), (x, Yb + 1.05, Z2 + 1.17), .12, .12, teinte(POUTRE)); poutre(M, (x * .9, Yb - .9, Z), (x, Yb + .04, Z2 + 1.05), .13, .13, teinte(POUTRE))
    poutre(M, (-1.75, Yb + 1.05, Z2 + 1.16), (1.75, Yb + 1.09, Z2 + 1.16), .12, .14, teinte(POUTRE), ref=(0, 0, 1)); [poutre(M, (x, Yb + .12, Z2 + 1.15), (x + .03, Yb + 1.03, Z2 + 1.16), .05, .05, teinte(SARCELLE)) for x in np.arange(-1.4, 1.5, .28)]
    for s in (-1, 1): poutre(M, (s * 1.65, Yb + 1.04, Z2 + .1), (s * 1.65, Yb + 1.06, Z2 + 1.15), .10, .10, teinte(POUTRE))
    porte(B, (0, Y0, Z + .02), (1, 0, 0), 1.1, 2.05, col=BLEU); porte(B, (0, Yb + .12, Z2 + .06), (1, 0, 0), .95, 1.9, col=SARCELLE)
    for s in (-1, 1): fenetre(B, (s * 1.75, Yb + 1.35, Z2 + .06), (1, 0, 0), .75, 1.0); fenetre(B, (s * (X2 + .06), Yb + 1.25, 0), (0, 0, -s), 1.1, 1.05, volets=BLEU); fenetre(B, (s * (X + .02), Y0 + 1.35, .2), (0, 0, -s), .9, .8)
    lame(M, (0, Y0 - .07, Z + .45), rx(-math.pi / 2), (1.9, .6, .14), teinte(BOIS)); B.mur((2 * X + .3, 3, 2 * Z + .3), (0, 1.4, 0)); B.mur((2 * X2 + .3, 5, 2 * Z2 + .3), (0, Yb + 2.4, 0)); B.mur((3.5, .2, 1.3), (0, Yb + .05, Z2 + .6)); B.rampe((0, Y0, Z + .2), (0, -.1, Z + 1.1), 2.0)
    lanterne(B, (-.95, Yb - .12, Z + .55), 1.); lanterne(B, (1.4, Yb + 1.0 - .02, Z2 + 1.3), .8, .5)
    # linge qui sèche
    corde(M, (X2, Yb + 1.6, -1.2), (X2 + 3.2, 2.3, -1.6), .015, .18); poutre(M, (X2 + 3.2, -.4, -1.6), (X2 + 3.2, 2.4, -1.6), .12, .12, teinte(POUTRE))
    return B

def maison_c():
    """case ronde en pierre, toit de palmes en deux jupes"""
    B = Bati(); r0, H = 2.75, 2.45; M = B['bois']; nb = 16
    for y in range(6):
        for k in range(nb):
            a = (k + .5 * (y % 2)) / nb * 2 * math.pi + .02 * math.sin(k * 3 + y); an = math.atan2(math.cos(a), math.sin(a))
            if y > 0 and abs(math.atan2(math.sin(a - math.pi / 2), math.cos(a - math.pi / 2))) < .24: continue
            boite(B['pierre'], (2 * math.pi * r0 / nb * (.93 + .1 * RV.random()), (H + .8) / 6 * (.95 + .1 * RV.random()), .45 * (1 + .25 * RV.random())), (math.cos(a) * r0, -.6 + (y + .5) * (H + .8) / 6, math.sin(a) * r0), ry(math.pi / 2 - a) @ rz((RV.random() - .5) * .06), teinte(PIERRE + [lin('#b9a883')], .13), b=.07, use=.28)
    tour(B['pierre'], [(r0 - .16, -.6), (r0 - .16, H + .2)], PIERRE[2] * .45, 20); tour(M, [(r0 + .05, H + .12), (r0 + .34, H + .12), (r0 + .34, H + .36), (r0 + .05, H + .36)], teinte(POUTRE), 14, plat=True)
    # palmes : lames longues en couronnes superposées
    for (y0, r1, y1, r2, n, l) in ((H + .02, r0 + 1.05, H + 1.35, 1.95, 34, 1.75), (H + .80, r0 + .42, H + 2.1, 1.25, 30, 1.75), (H + 1.55, 2.35, H + 2.95, .62, 24, 1.8), (H + 2.35, 1.55, H + 3.75, .08, 16, 1.9)):
        for rep in range(2):
            for k in range(n):
                a = (k + .5 * rep) / n * 2 * math.pi + (RV.random() - .5) * .06; d = np.array([math.cos(a), 0, math.sin(a)]); p0 = d * (r1 * (1 + .03 * RV.random())) + [0, y0 - .10 * RV.random() - .05 * rep, 0]; p1 = d * r2 + [0, y1, 0]; y = norm(p1 - p0); x = np.cross([0, 1, 0], d); z = np.cross(x, y); z = z if z[1] > 0 else -z; bardeau(M, (p0 + p1) / 2 + z * (.03 + .03 * rep), x, y, z, 2 * math.pi * r1 / n * 1.15, np.linalg.norm(p1 - p0), .045, teinte(PAILLE, .2))
    tour(M, [(r0 + .2, H + .25), (.1, H + 3.6)], SOMBRE, 14, ao=.6) if False else None; tour(M, [(.02, H + 3.45), (.20, H + 3.5), (.16, H + 3.85), (.05, H + 4.1), (0, H + 4.15)], teinte(POUTRE), 8)
    tour(M, [(0, H + .18), (r0 + .1, H + .16)], SOMBRE, 16)
    porte(B, (0, .12, r0 + .10), (1, 0, 0), 1.1, 2.05, col=SARCELLE)
    for a in (.35, math.pi - .35, -math.pi / 2): d = np.array([math.cos(a), 0, math.sin(a)]); fenetre(B, d * (r0 + .17) + [0, 1.35, 0], np.cross([0, 1, 0], d), .8, .85, n=d, volets=[ROUGE, JAUNE, BLEU][int(abs(a * 3)) % 3])
    for k in range(12): a = (k + .5) / 12 * 2 * math.pi; B.mur((1.55, H + 1, .5), (math.cos(a) * r0, H / 2, math.sin(a) * r0), ry(math.pi / 2 - a))
    B.mur((5, 1.6, 5), (0, H + 1.2, 0)); lame(M, (0, .03, r0 + .5), rx(-math.pi / 2), (1.8, .6, .14), teinte(BOIS)); lanterne(B, (1.0, H - .02, r0 + .55), 1.)
    for (x, z, e) in ((-2.4, 2.6, .8), (-3.0, 2.0, .62)): caisse(B, e, (x, -.05, z), ry(x)); B.mur((e, e * .8, e), (x, e * .4, z), ry(x))
    for k in range(9): a = k * 1.7; boule(B['uni'], .12, (-2.4 + .2 * math.cos(a), .64, 2.6 + .2 * math.sin(a)), teinte([lin('#e07b2b'), lin('#e8b13a')]), 8, 6)
    return B

def puits():
    B = Bati(); n = 13
    for y in range(3):
        for k in range(n): a = (k + .5 * (y % 2)) / n * 2 * math.pi; boite(B['pierre'], (.52, .36, .36), (math.cos(a) * 1.0, -.15 + y * .34, math.sin(a) * 1.0), ry(math.pi / 2 - a) @ rz((RV.random() - .5) * .08), teinte(PIERRE), b=.07, use=.28)
    for k in range(11): a = k / 11 * 2 * math.pi; boite(B['pierre'], (.66, .14, .50), (math.cos(a) * 1.0, .82, math.sin(a) * 1.0), ry(math.pi / 2 - a), teinte(PIERRE) * 1.12, b=.05)
    tour(B['uni'], [(.82, -.5), (.82, .8)], lin('#26282c'), 14); tour(B['uni'], [(0, .25), (.82, .25)][::-1], lin('#15414a'), 14)
    for s in (-1, 1): poutre(B['bois'], (s * 1.1, -.2, 0), (s * 1.02, 2.75, 0), .20, .20, teinte(POUTRE), ref=(0, 0, 1))
    poutre(B['bois'], (-1.35, 2.0, 0), (1.35, 2.03, 0), .15, .15, teinte(POUTRE), ref=(0, 0, 1)); tube(B['bois'], [(x, 2.015, 0) for x in np.linspace(-.4, .4, 9)], .13, CORDE, 8, bruit=.0); poutre(B['bois'], (1.4, 2.03, 0), (1.45, 1.62, .1), .07, .07, teinte(POUTRE)); corde(B['bois'], (.1, 1.95, .12), (.1, 1.28, .12), .02)
    tour(B['bois'], [(0, 0), (.17, 0), (.21, .34), (.18, .34), (.16, .1), (0, .1)], teinte(BOIS), 10, (.1, .93, .12)); tour(B['metal'], [(.19, .08), (.205, .12), (.2, .16)], FER, 10, (.1, .93, .12)); tube(B['metal'], [(.1 + .2 * math.cos(t), 1.25 + .17 * math.sin(t), .12) for t in np.linspace(0, 3.14, 7)], .012, FER, 4)
    for s in (-1, 1): toit(B['bois'], (-1.55, 2.35, s * 1.0), (1.55, 2.35, s * 1.0), (-1.5, 3.25, 0), (1.5, 3.25, 0), [lin('#4f8f88'), lin('#5aa197'), lin('#8b7f6e')], .42, (.3, .5), .05, .08)
    lanterne(B, (0, 2.85, 0), .9) if False else None; lanterne(B, (-1.3, 2.0, 0), .9)
    for k in range(8): a = (k + .5) / 8 * 2 * math.pi; B.mur((.9, 1.4, .5), (math.cos(a) * 1.0, .2, math.sin(a) * 1.0), ry(math.pi / 2 - a))
    return B

def vigie():
    """tour de guet : quatre mâts, une échelle et un nid-de-pie d'où l'on voit tout le village"""
    B = Bati(); M = B['bois']; H = 9.0
    for sx in (-1, 1):
        for sz in (-1, 1): poutre(M, (sx * 1.75, -.7, sz * 1.75), (sx * 1.15, H + .1, sz * 1.15), .30, .30, teinte(POUTRE), ref=(0, 0, 1)); B.mur((.4, 3, .4), (sx * 1.66, 1.2, sz * 1.66))
    for i, y in enumerate((2.6, 5.4, 8.0)):
        k = 1.75 - .6 * y / H
        for s in (-1, 1): poutre(M, (-k, y, s * k), (k, y + .06, s * k), .20, .18, teinte(POUTRE), ref=(0, 0, 1)); poutre(M, (s * k, y, -k), (s * k, y - .05, k), .20, .18, teinte(POUTRE)); k2 = 1.75 - .6 * max(y - 2.6, 0) / H; poutre(M, (s * k2, max(y - 2.6, .1), -k2), (s * k, y, k), .13, .13, teinte(BOIS)); poutre(M, (k2 * s, max(y - 2.6, .1), -k2), (-k * s, y, -k), .13, .13, teinte(BOIS))
    for i in range(9): z = -1.75 + (i + .5) * 3.5 / 9; lame(M, (0, H + .12, z), rx(-math.pi / 2), (3.6, .38, .09), teinte(BOIS)) if not (z > .55 and z < 9) else [lame(M, (sg * 1.18 - .1 * 0, H + .12, z), rx(-math.pi / 2), (1.25, .38, .09), teinte(BOIS)) for sg in (-1, 1)]
    B.mur((3.6, .2, 2.4), (0, H + .06, -.55)); [B.mur((1.25, .2, 1.2), (s * 1.18, H + .06, 1.2)) for s in (-1, 1)]
    for sx in (-1, 1):
        for sz in (-1, 1): poutre(M, (sx * 1.7, H, sz * 1.7), (sx * 1.7, H + 2.75, sz * 1.7), .16, .16, teinte(POUTRE), ref=(0, 0, 1))
    for y in (.55, 1.05):
        for s in (-1, 1): poutre(M, (s * 1.7, H + y, -1.75), (s * 1.7, H + y + .03, 1.75), .11, .09, teinte(POUTRE)); 
        poutre(M, (-1.75, H + y, -1.7), (1.75, H + y, -1.7), .11, .09, teinte(POUTRE), ref=(0, 0, 1)); [poutre(M, (s * 1.75, H + y, 1.7), (s * .52, H + y, 1.7), .11, .09, teinte(POUTRE), ref=(0, 0, 1)) for s in (-1, 1)]
    for s in (-1, 1): B.mur((.15, 1.3, 3.5), (s * 1.72, H + .7, 0)); B.mur((1.2, 1.3, .15), (s * 1.15, H + .7, 1.72))
    B.mur((3.5, 1.3, .15), (0, H + .7, -1.72))
    for k in range(4): R = ry(k * math.pi / 2); toit(M, R @ np.array([-2.25, H + 2.55, 2.25]), R @ np.array([2.25, H + 2.55, 2.25]), R @ np.array([-.05, H + 3.95, .05]), R @ np.array([.05, H + 3.95, .05]), PAILLE, .5, (.28, .5), .05, .05, long=1.4)
    # échelle côté +z
    for s in (-1, 1): poutre(M, (s * .33, -.3, 2.35), (s * .30, H + 1.15, 1.50), .10, .12, teinte(BOIS), ref=(1, 0, 0))
    for i in range(24): t = (i + .7) / 25; poutre(M, (-.36, t * (H + .9), 2.33 - .84 * t), (.36, t * (H + .9) + .02, 2.33 - .84 * t), .07, .07, teinte(BOISG), ref=(0, 0, 1))
    B.rep['echelleBas'] = (0, 0, 2.9); B.rep['echelleHaut'] = (0, H + .17, .1); poutre(M, (0, H + 3.8, 0), (0, H + 6.6, 0), .13, .13, teinte(POUTRE), ref=(0, 0, 1), fuseau=.6); boule(B['metal'], .12, (0, H + 6.65, 0), LAITON, 8, 6); B.rep['pavillon'] = (0, H + 6.3, 0); lanterne(B, (0, H + 2.6, 0), 1.2, 1.2)
    # cloche
    tour(B['metal'], [(.20, 0), (.17, .04), (.12, .18), (.09, .27), (0, .30)], LAITON, 12, (1.2, H + 1.95, -1.2)); corde(M, (1.2, H + 2.25, -1.2), (1.2, H + 2.75, -1.2), .02)
    return B

def quai(prof, L=30., Y=1.35):
    """ponton de planches ; part de z = 0 (plage) vers +z (le large) ; prof(z) = hauteur du fond"""
    B = Bati(); M = B['bois']; l = 2.8; n = int(L / .40)
    for i in range(n): z = (i + .5) * L / n; lame(M, (.05 * math.sin(i * 2.3), Y - .04 + .02 * math.sin(i * 1.9), z), rx(-math.pi / 2) @ rz((RV.random() - .5) * .03) @ ry(math.pi / 2) @ rz(math.pi / 2) if False else np.stack([[1, 0, 0], [0, 0, -1], [0, 1, 0]], 1) @ rz((RV.random() - .5) * .035), (l * (1 + .06 * RV.random()), L / n * .95, .08), teinte(BOISG + BOIS[:2], .14))
    zt = L - 1.6; T = 8.4
    for i in range(int(T / .42)):
        x = -T / 2 + (i + .5) * T / int(T / .42)
        if abs(x) > l / 2: lame(M, (x, Y - .035, zt), np.stack([[0, 0, 1], [1, 0, 0], [0, 1, 0]], 1) @ rz((RV.random() - .5) * .03), (3.1, .40, .08), teinte(BOISG + BOIS[:2], .14))
    for s in (-1, 1): poutre(M, (s * 1.15, Y - .20, .1), (s * 1.15, Y - .20, L - .1), .20, .22, teinte(POUTRE)); poutre(M, (-T / 2, Y - .20, zt + s * 1.2), (T / 2, Y - .20, zt + s * 1.2), .20, .22, teinte(POUTRE), ref=(0, 0, 1))
    pil = [(s * 1.28, z, .5 + .35 * RV.random()) for z in np.arange(1.6, L - 3, 3.6) for s in (-1, 1)] + [(x, zt + s * 1.35, .55) for x in (-T / 2 + .2, -T / 4 - .6, T / 4 + .6, T / 2 - .2) for s in (-1, 1)]
    for x, z, h in pil: a = (RV.random() - .5) * .10; y0 = prof(z) - .8; tube(M, [(x + a, y0, z), (x + a * .4, (y0 + Y) / 2, z + .03), (x, Y + h, z)], [.17, .165, .15], [SOMBRE * .8, teinte(POUTRE), teinte(POUTRE) * 1.2], 8); tour(M, [(.17, 0), (.19, .05), (.17, .16)], CORDE * .9, 8, (x, Y + h - .32, z)); B.mur((.3, Y + h - y0, .3), (x, (Y + h + y0) / 2, z))
    dr = sorted([p for p in pil if p[0] > 0 and p[1] < L - 4], key=lambda p: p[1]); ga = [p for p in pil if p[0] < 0 and p[1] < L - 4]
    for li in (dr, sorted(ga, key=lambda p: p[1])):
        for a, b in zip(li, li[1:]): corde(M, (a[0], Y + a[2] - .22, a[1]), (b[0], Y + b[2] - .22, b[1]), .028, .18)
    B.mur((l, .24, L + .4), (0, Y - .12, L / 2 - .2)); B.mur((T, .24, 3.1), (0, Y - .12, zt)); B.rampe((0, Y, .3), (0, 2.42, -2.6), l); 
    for i in range(6): lame(M, (0, Y + .05 + i * .15, -.15 - i * .48), np.stack([[1, 0, 0], [0, 0, -1], [0, 1, 0]], 1), (l * .95, .50, .09), teinte(BOISG)); 
    for s in (-1, 1): poutre(M, (s * 1.2, Y - .1, .2), (s * 1.2, 2.25, -2.9), .18, .24, teinte(POUTRE))
    for (x, z) in ((1.28, 8.8), (-1.28, 19.6), (T / 2 - .2, zt - 1.35)): poutre(M, (x, Y, z), (x * 1.02, Y + 2.6, z), .15, .15, teinte(POUTRE), ref=(0, 0, 1)); poutre(M, (x, Y + 2.5, z), (x - np.sign(x) * .55, Y + 2.62, z), .10, .10, teinte(POUTRE), ref=(0, 0, 1)); lanterne(B, (x - np.sign(x) * .5, Y + 2.56, z), 1.15); B.mur((.2, 2.4, .2), (x, Y + 1.2, z))
    tonneau(B, .36, .9, (-T / 2 + .7, Y, zt - .8)); tonneau(B, .33, .85, (-T / 2 + 1.4, Y, zt - .9)); caisse(B, .75, (-T / 2 + .75, Y, zt + .3), ry(.2)); B.mur((1.6, .9, .8), (-T / 2 + 1.0, Y + .4, zt - .85)); B.mur((.75, .6, .75), (-T / 2 + .75, Y + .3, zt + .3), ry(.2))
    for k in range(5): tour(M, [(.30 - .02 * k, .03 + k * .055), (.34 - .02 * k, .055 + k * .055), (.30 - .02 * k, .08 + k * .055), (.22, .055 + k * .055)], CORDE * (.9 + .04 * k), 14, (T / 2 - 1.0, Y, zt + .6))
    for s in (-1, 1): x = s * 2.7; tour(B['metal'], [(.09, 0), (.07, .05), (.07, .16), (.0, .17)], FER, 8, (x, Y, zt + 1.2)); poutre(B['metal'], (x - .18, Y + .17, zt + 1.2), (x + .18, Y + .19, zt + 1.2), .07, .07, FER)
    # échelle pour remonter de l'eau
    for s in (-1, 1): poutre(M, (T / 2 + .06, -2.2, zt + s * .28), (T / 2 + .06, Y + .75, zt + s * .28), .08, .08, teinte(BOISG), ref=(0, 0, 1))
    for i in range(9): poutre(M, (T / 2 + .06, -1.9 + i * .38, zt - .3), (T / 2 + .06, -1.9 + i * .38, zt + .3), .06, .06, teinte(BOISG))
    B.rep['echelle'] = (T / 2 + .7, 0, zt); B.rep['bout'] = (T / 2 - .8, Y, zt); B.rep['amarre'] = (0, 0, L + 1.6); return B

def pont(L=15.):
    """pont en dos d'âne, de grosses planches sur deux arches"""
    B = Bati(); M = B['bois']; l = 2.7; f = lambda t: .95 * (1 - (2 * t - 1) ** 2); n = int(L / .42); P = lambda t: np.array([0, f(t), (t - .5) * L])
    for i in range(n): t = (i + .5) / n; d = norm(P(t + .01) - P(t - .01)); lame(M, P(t) + [.04 * math.sin(i * 2.1), -.04, 0], np.stack([[1, 0, 0], -d, np.cross([1, 0, 0], -d)], 1) @ rz((RV.random() - .5) * .03), (l * (1 + .07 * RV.random()), L / n * .96, .09), teinte(BOIS + BOISG, .14))
    k = 9
    for s in (-1, 1):
        for i in range(k): a, b = P(i / k), P((i + 1) / k); o = np.array([s * 1.12, -.24, 0]); poutre(M, a + o, b + o, .24, .30, teinte(POUTRE)); o2 = np.array([s * 1.30, 1.02, 0]); poutre(M, a + o2, b + o2, .13, .15, teinte(POUTRE)); o3 = np.array([s * 1.30, .55, 0]); poutre(M, a + o3, b + o3, .09, .10, teinte(BOIS))
        for i in range(k + 1): p = P(i / k); g = i in (0, k); poutre(M, p + [s * 1.28, -.5, 0], p + [s * 1.32, 1.35 if g else 1.05, 0], .24 if g else .13, .24 if g else .13, teinte(POUTRE), ref=(0, 0, 1))
        for i in range(k): B.rampe(P(i / k) + [s * 1.32, 1.1, 0], P((i + 1) / k) + [s * 1.32, 1.1, 0], .16, 1.2)
        for t, sg in ((.02, 1), (.98, -1)): poutre(M, P(t) + [s * 1.05, -2.2, sg * .6], P(t + sg * .20) + [s * 1.05, -.35, 0], .24, .24, teinte(POUTRE)); 
        for z in (-1, 1): lanterne(B, (s * 1.32, 1.35 + f(0) + .50, z * L / 2), 1.05, .8 if s * z > 0 else 0.)
    for i in range(k): B.rampe(P(i / k), P((i + 1) / k), l, .2)
    for s in (-1, 1): moellons(B['pierre'], (-1.6, -2.0, s * (L / 2 - .1)) if s > 0 else (1.6, -2.0, s * (L / 2 - .1)), (s, 0, 0), 3.2, 1.75, .6, (.8, .5), n=(0, 0, -s)); B.rampe((0, 0, s * L / 2 - s * .1), (0, -.7, s * (L / 2 + 2.2)), l)
    return B

def lampadaire():
    B = Bati(); poutre(B['bois'], (0, -.5, 0), (.06, 3.0, 0), .17, .17, teinte(POUTRE), ref=(0, 0, 1)); poutre(B['bois'], (.04, 2.8, 0), (.75, 2.98, 0), .11, .11, teinte(POUTRE), ref=(0, 0, 1)); poutre(B['bois'], (.05, 2.3, 0), (.45, 2.86, 0), .08, .08, teinte(BOIS), ref=(0, 0, 1)); lanterne(B, (.66, 2.92, 0), 1.35, 1.2)
    for k in range(5): a = k * 1.26; boite(B['pierre'], (.26, .2, .26), (math.cos(a) * .2, .02, math.sin(a) * .2), ry(a), teinte(PIERRE), b=.06)
    B.mur((.2, 3, .2), (0, 1.3, 0)); return B
def etal(k):
    """étal du marché : poissons ou fruits sous une toile rayée"""
    B = Bati(); M = B['bois']; c1, c2 = [(SARCELLE[0], CREME[1]), (JAUNE[0], CREME[1])][k]
    for sx in (-1, 1):
        for z, h in ((-.7, 2.7), (.75, 2.25)): poutre(M, (sx * 1.35, -.2, z), (sx * 1.35, h, z), .11, .11, teinte(POUTRE), ref=(0, 0, 1)); B.mur((.12, 2.2, .12), (sx * 1.35, 1.1, z))
    for i in range(3): lame(M, (0, .86, -.05 + (i - 1) * .33), rx(-math.pi / 2 + .12), (2.7, .32, .06), teinte(BOIS))
    for i in range(6): lame(M, (-1.12 + i * .45, .42, .48), rz(math.pi / 2), (.8, .44, .05), teinte(BOIS))
    B.mur((2.7, 1.0, 1.1), (0, .45, 0)); P, F, C, na = [], [], [], 16
    for i in range(na + 1):
        for j in range(4): u, v = i / na, j / 3; P.append((-1.6 + 3.2 * u, 2.78 - .50 * v - .10 * math.sin(v * 3.14) - .03 * math.sin(u * 25) * v, -.85 + 1.95 * v)); C.append(c1 if int(u * 7.999) % 2 == 0 else c2)
    for i in range(na):
        for j in range(3): a = i * 4 + j; F += [(a, a + 1, a + 4), (a + 1, a + 5, a + 4)]
    B['tissu'].ajouter(P, F, None, np.array(C))
    for i in range(8): x = -1.4 + .4 * i; B['tissu'].ajouter([(x - .2, 2.29, 1.1), (x + .2, 2.29, 1.1), (x + .17, 2.08, 1.12), (x, 2.0, 1.12), (x - .17, 2.08, 1.12)], [(0, 4, 1), (1, 4, 2), (2, 4, 3)], np.tile([0, .2, 1.], (5, 1)), c1 if i % 2 == 0 else c2)
    for q in range(4):
        x = -1.0 + q * .67; boite(M, (.58, .12, .5), (x, .95, .02), rx(.12), teinte(BOIS) * .8, b=.02); 
        for j in range(10 if k else 4):
            if k: boule(B['uni'], .085, (x + (j % 4 - 1.5) * .13, 1.03 + .03 * (j // 4 % 2), -.12 + (j // 4) * .15), teinte([[lin('#d8402f')], [lin('#ef8f2a')], [lin('#f0d043')], [lin('#8fb83c')]][q], .12), 8, 6)
            else: p = np.array([x + (j - 1.5) * .13, 1.04, .02]); boule(B['uni'], (.05, .035, .19), p, np.array([teinte([lin('#8fb3c4'), lin('#6f95b5'), lin('#d98a6a')]), lin('#e8efee')]), 8, 6); B['uni'].ajouter([p + [0, 0, .16], p + [.07, .0, .27], p + [-.07, .0, .27]], [(0, 1, 2), (0, 2, 1)], np.tile([0, 1., 0], (3, 1)), lin('#7f9fb0'))
    lanterne(B, (0, 2.32, .75), .85, .7); return B
def charrette():
    B = Bati(); M = B['bois']
    for i in range(4): lame(M, (-.45 + i * .3, .72, 0), np.stack([[0, 0, 1], [1, 0, 0], [0, 1, 0]], 1), (2.0, .29, .06), teinte(BOIS))
    for s in (-1, 1): lame(M, (s * .62, .92, 0), ry(math.pi / 2), (2.0, .34, .06), teinte(SARCELLE)); poutre(M, (s * .5, .68, .9), (s * .42, .95, 2.3), .08, .08, teinte(POUTRE)); o = np.array([s * .78, .55, -.1]); tour(M, [(.50, -.05), (.60, -.05), (.60, .05), (.50, .05), (.50, -.05)], teinte(POUTRE), 16, o, rz(math.pi / 2)); [poutre(M, o, o + np.array([0, math.cos(a), math.sin(a)]) * .54, .06, .06, teinte(BOIS)) for a in np.arange(0, 6.2, 1.047)]
    lame(M, (0, .92, -1.0), ID, (1.2, .34, .06), teinte(SARCELLE)); [boule(B['uni'], (.2, .16, .2), (-.3 + .3 * (k % 3), .84, -.6 + .35 * (k // 3)), teinte([lin('#c79d55'), lin('#e0c080')]), 9, 6) for k in range(9)]; B.mur((1.6, 1.1, 2.1), (0, .55, 0)); return B
def tas_tonneaux():
    B = Bati(); tonneau(B, .38, 1.0, (0, -.03, 0)); tonneau(B, .36, .95, (.82, -.03, .15)); tonneau(B, .38, 1.0, (.36, -.03, -.72)); tonneau(B, .36, .95, (.95, .34, .95), rx(math.pi / 2)); B.mur((1.6, 1, 1.5), (.4, .5, -.15)); B.mur((.75, .7, 1), (.95, .35, 1.4)); return B
def caisses():
    B = Bati(); caisse(B, .95, (0, -.04, 0), ry(.1)); caisse(B, .75, (.95, -.04, .1), ry(-.3)); caisse(B, .7, (.1, .74, .02), ry(.5)); B.mur((.95, .76, .95), (0, .38, 0), ry(.1)); B.mur((.75, .6, .75), (.95, .3, .1), ry(-.3)); B.mur((.7, .56, .7), (.1, 1.0, .02), ry(.5)); return B
def canon():
    B = Bati(); m = B['metal']; R = rx(1.42); tour(m, [(0, -.75), (.13, -.74), (.22, -.62), (.245, -.55), (.22, -.48), (.20, .1), (.215, .14), (.18, .2), (.155, .85), (.20, .90), (.20, 1.0), (.10, 1.0), (.09, .6), (0, .6)], FER * 1.25, 14, (0, .72, 0), R); boule(m, .07, (0, .60, -.85), FER, 8, 6)
    for s in (-1, 1): boite(B['bois'], (.12, .42, 1.3), (s * .30, .42, -.15), ID, teinte(POUTRE), b=.03); [tour(B['bois'], [(0, -.06), (.2, -.06), (.2, .06), (0, .06)], teinte(BOIS), 12, (s * .42, .2, z), rz(math.pi / 2)) for z in (-.6, .3)]
    for k in range(6): boule(m, .13, (.75 + .27 * (k % 3) - .13 * (k // 3) * -1 * (k > 2), .13 + .22 * (k > 2), .1 * (k > 2)), FER, 9, 7)
    B.mur((.9, .9, 1.9), (0, .45, 0)); return B
def ancre():
    B = Bati(); m = B['metal']; c = FER * 1.2; poutre(m, (0, .1, 0), (0, 2.3, 0), .15, .13, c, ref=(0, 0, 1)); poutre(B['bois'], (-.85, 2.0, 0), (.85, 2.04, 0), .17, .17, teinte(POUTRE), ref=(0, 0, 1)); tube(m, [(math.sin(a) * .95, .95 - math.cos(a) * .95, 0) for a in np.linspace(-1.35, 1.35, 13)], [.05, .07, .08, .09, .09, .1, .1, .1, .09, .09, .08, .07, .05], c, 7); [boite(m, (.36, .30, .06), (s * .93, .80, 0), rz(s * .5), c, b=.02) for s in (-1, 1)]; tube(m, [(.19 * math.cos(t), 2.45 + .19 * math.sin(t), 0) for t in np.linspace(0, 6.28, 13)], .035, c, 6)
    for k in range(5): boite(B['pierre'], (.5, .35, .45), (math.cos(k * 1.26) * .4, -.02, math.sin(k * 1.26) * .35), ry(k), teinte(PIERRE), b=.08)
    B.mur((.5, 2.2, .4), (0, 1.1, 0)); return B
def rangee_bancs():
    B = Bati(); banc(B, (0, 0, 0), ID, 1.9); B.mur((1.9, .48, .35), (0, .24, 0)); return B
def feu():
    B = Bati()
    for k in range(11): a = k / 11 * 6.283; boite(B['pierre'], (.38, .30, .30), (math.cos(a) * .82, .06, math.sin(a) * .82), ry(-a + .1 * k), teinte(PIERRE), b=.08)
    for k in range(6): a = k * 1.047; poutre(B['bois'], (math.cos(a) * .55, .05, math.sin(a) * .55), (math.cos(a) * .06, .52, math.sin(a) * .06), .13, .13, SOMBRE * .8)
    tour(B['uni'], [(.75, .02), (0, .06)], lin('#2a201c'), 12); B.lampe((0, .9, 0), 1.8); B.mur((1.7, .5, 1.7), (0, .1, 0)); return B
def epouvantail(): pass
def filets():
    """séchoir à filets"""
    B = Bati(); M = B['bois']
    for s in (-1, 1): poutre(M, (s * 1.6, -.4, 0), (s * 1.55, 2.0, 0), .13, .13, teinte(POUTRE), ref=(0, 0, 1)); B.mur((.15, 2, .15), (s * 1.6, 1, 0))
    poutre(M, (-1.75, 1.95, 0), (1.75, 1.92, 0), .09, .09, teinte(POUTRE), ref=(0, 0, 1)); n, m = 13, 7; g = lambda i, j: np.array([-1.4 + 2.8 * i / (n - 1), 1.9 - 1.5 * j / (m - 1) * (1 + .1 * math.sin(i * 1.3)), .10 * math.sin(i * 1.1) + .25 * j / (m - 1)])
    for i in range(n):
        for j in range(m - 1):
            for d in (-1, 1):
                if 0 <= i + d < n: tube(M, [g(i, j), g(i + d, j + 1)], .008, CORDE * .8, 3, bout=(False, False))
    [boule(B['uni'], .07, g(i, m - 1), teinte([ROUGE[1], JAUNE[0]]), 7, 5) for i in range(0, n, 2)]; return B

def cloture():
    """travée de clôture de 2 m : piquet et deux lisses fendues, de travers"""
    B = Bati(); M = B['bois']; c = [lin('#a08a6c'), lin('#8f7a5e'), lin('#b09a7a')]
    poutre(M, (0, -.45, -1), (.03, 1.06, -1.02), .13, .12, teinte(c), ref=(0, 0, 1), fuseau=.8)
    for y0, y1 in ((.36, .42), (.80, .74)): poutre(M, (.05, y0, -1.12), (.05, y1, 1.12), .12, .07, teinte(c))
    for k, z in enumerate((-.45, .08, .55)): lame(M, (.10, .55 + .03 * math.sin(k * 2), z), ry(math.pi / 2) @ rz(math.pi / 2 + (RV.random() - .5) * .10), (.92 + .12 * RV.random(), .13, .04), teinte(c))
    B.mur((.16, 1.4, 2.0), (0, .4, 0)); return B
def chou(B, c, r=.2, col=lin('#6fa05a')):
    c = np.asarray(c, float)
    for k in range(9): a = k * 2.4; e = .35 + .10 * k; fronde(B['jardin'], c + [0, .03, 0], a, min(e, 1.3), r * (1.7 - .11 * k), r * (1.9 - .12 * k), .3 - .9 * (k > 5), 8, np.array([col * .8, col * (1.1 + .06 * k)]), 3, .2, (.5, 1.))
    boule(B['uni'], r * .62, c + [0, r * .62, 0], np.array([col * .7, col * 1.35]), 8, 6)
def courge(B, c, r=.2, col=lin('#e07a24')):
    c = np.asarray(c, float)
    for k in range(7): a = k / 7 * 6.283; boule(B['uni'], (r * .46, r * .66, r * .46), c + [math.cos(a) * r * .5, r * .6, math.sin(a) * r * .5], np.array([col * .6, col * 1.1]), 7, 6)
    tube(B['uni'], [c + [0, r * 1.15, 0], c + [.02, r * 1.4, .01], c + [.06, r * 1.55, .02]], [.028, .022, .02], lin('#6c8a3a'), 5)
def jardinet(k, L=4.6, P=4.8):
    """potager clos : planches de terre, légumes selon la variante, clôture basse et portillon"""
    B = Bati(); M = B['bois']; TER = lin('#4a3222'); c = [lin('#a08a6c'), lin('#8f7a5e')]
    for i in range(3):
        x = (i - 1) * 1.36; boule(B['uni'], (.52, .20, 1.85), (x, .04, 0), np.array([TER * .7, TER * 1.15]), 14, 6, bosse=.12, f=6)
        for s in (-1, 1): lame(M, (x + s * .56, .08, 0), ry(s * math.pi / 2), (3.9, .24, .05), teinte(c))
        n = 7
        for j in range(n):
            z = -1.6 + 3.2 * j / (n - 1); p = np.array([x + .06 * math.sin(j * 3), .20, z])
            if k == 0:
                if i == 0: chou(B, p, .20)
                elif i == 1: [fronde(B['jardin'], p + [dx, 0, 0], q * 1.2 + j, 1.35 - .15 * (q % 2), .38, .15, .5, 5, np.array([lin('#3d8a3a'), lin('#8fc54f')]), 3, .1) for dx in (-.2, .18) for q in range(5)]; [boule(B['uni'], (.035, .05, .035), p + [dx, .01, 0], lin('#e8792a'), 6, 4) for dx in (-.2, .18)]
                else: chou(B, p, .18, lin('#8a5a86'))
            elif k == 1:
                if i == 1: j % 2 == 0 and courge(B, p, .21 + .05 * math.sin(j)); [fronde(B['jardin'], p + [.2 * math.cos(q), 0, .2 * math.sin(q)], q * 2.1 + j, .7, .42, .40, .7, 8, np.array([lin('#3d7a35'), lin('#8fb84a')]), 3, .25) for q in range(3)]
                else:
                    poutre(M, p - [0, .1, 0], p + [.02, 1.35, 0], .045, .045, teinte(c)); [carte(B['jardin'], p + [.10 * math.cos(q * 2.4), .25 + .14 * q, .10 * math.sin(q * 2.4)], np.array([math.cos(q), 0, math.sin(q)]), np.array([0, -1., 0]), .20, 0, lin('#4f9440') * (.8 + .06 * q), norm(np.array([math.cos(q * 2.4), .6, math.sin(q * 2.4)]))) for q in range(7)]; [boule(B['uni'], .055, p + [.17 * math.cos(q * 2.1), .32 + .2 * q, .17 * math.sin(q * 2.1)], np.array([lin('#a02a1c'), lin('#e8452c')]), 7, 5) for q in range(4)]
            else:
                [carte(B['jardin'], p + [.18 * (q % 2 - .5), .22, .16 * (q // 2 - .5)], np.array([math.cos(q + j), 0, math.sin(q + j)]), np.array([0, -1., 0]), .30, [13, 12, 14][i], np.array([1., 1., 1.]), np.array([0, 1., 0])) for q in range(4)]
    if k == 2:  # ruches
        for x, z in ((-1.7, -2.0),): 
            for q in range(6): t = q / 5; tour(B['uni'], [(.27 * math.cos(t * 1.35) + .02, 0), (.27 * math.cos(t * 1.35) + .05, .035), (.27 * math.cos(t * 1.35) + .02, .07)], teinte(PAILLE), 12, (x, .42 + .072 * q, z))
            boule(B['uni'], (.27, .44, .27), (x, .40, z), PAILLE[0], 12, 8); boule(B['uni'], (.05, .05, .03), (x, .5, z + .27), SOMBRE * .4, 6, 5); boite(M, (.7, .40, .7), (x, .2, z), ID, teinte(c))
    if k == 1:  # épouvantail
        o = np.array([.68, 0, -.9]); poutre(M, o - [0, .3, 0], o + [0, 1.7, 0], .07, .07, teinte(c)); poutre(M, o + [-.62, 1.32, 0], o + [.62, 1.36, 0], .06, .06, teinte(c), ref=(0, 0, 1)); boule(B['tissu'], (.16, .19, .16), o + [0, 1.75, 0], lin('#d9c08c'), 10, 7); tour(B['tissu'], [(.30, .55), (.24, 1.0), (.20, 1.45), (.05, 1.52)], ROUGE[0], 9, o); [tour(B['tissu'], [(.10, 0), (.08, .45)], ROUGE[1], 7, o + [s * .16, 1.34, 0], rz(-s * math.pi / 2)) for s in (-1, 1)]; tour(B['tissu'], [(.36, 0), (.34, .03), (.17, .06), (.13, .24), (0, .26)], PAILLE[0], 12, o + [0, 1.86, 0], rx(-.12)); [boule(B['uni'], .022, o + [s * .06, 1.79, .15], SOMBRE * .3, 5, 4) for s in (-1, 1)]
    for s in (-1, 1):
        for (a, b) in (((-L / 2, s * P / 2), (L / 2, s * P / 2)), ((s * L / 2, -P / 2), (s * L / 2, P / 2))):
            a, b = np.array([a[0], 0, a[1]]), np.array([b[0], 0, b[1]]); d = norm(b - a); T = np.linalg.norm(b - a); n = int(T / .26); trou = s > 0 and abs(d[0]) > .5
            for i in range(n + 1):
                t = i / n
                if trou and .38 < t < .62: continue
                h = .68 + .10 * math.sin(i * 1.7); p = a + (b - a) * t; lame(M, p + [0, h / 2 - .1, 0], np.stack([[0, 1, 0], -d, np.cross([0, 1, 0], -d)], 1) @ rz((RV.random() - .5) * .10), (h + .2, .12, .035), teinte(c))
            for (t0, t1) in (((0, .38), (.62, 1)) if trou else ((0, 1),)):
                for y in (.18, .48): poutre(M, a + (b - a) * t0 + [0, y, 0], a + (b - a) * t1 + [0, y + .02, 0], .06, .05, teinte(c), ref=(0, 1, 0)); 
                m = (t0 + t1) / 2; w = (t1 - t0) * T; B.mur((w if abs(d[0]) > .5 else .14, 1.2, w if abs(d[2]) > .5 else .14), a + (b - a) * m + [0, .4, 0])
    return B
def buches():
    """bûches rangées sous un petit appentis"""
    B = Bati(); M = B['bois']; 
    for y in range(5):
        for i in range(9 - y % 2): boule(B['uni'], .001, (0, 0, 0), SOMBRE, 4, 3) if False else None; r = .125 + .02 * RV.random(); p = np.array([-1.05 + (i + .5 * (y % 2)) * .262, .13 + y * .225, 0]); tube(M, [p + [0, 0, -.42 + .05 * RV.random()], p + [0, 0, .42 + .05 * RV.random()]], r, teinte([lin('#6d5138'), lin('#7d6044'), lin('#5b4431')]), 7, bout=(False, False)); [tour(M, [(0, 0), (r, 0)][::-1], teinte([lin('#d3ab76'), lin('#c79a63')], .08), 7, p + [0, 0, s * .45], rx(-s * math.pi / 2)) for s in (1,)]
    for s in (-1, 1): poutre(M, (s * 1.32, -.3, .5), (s * 1.3, 1.75, .5), .12, .12, teinte(POUTRE), ref=(0, 0, 1)); poutre(M, (s * 1.32, -.3, -.5), (s * 1.3, 2.05, -.5), .12, .12, teinte(POUTRE), ref=(0, 0, 1))
    toit(M, (-1.55, 1.68, .85), (1.55, 1.68, .85), (-1.55, 2.18, -.75), (1.55, 2.18, -.75), BOISG, .5, (.3, .5), .05, .04); poutre(M, (1.75, -.05, .5), (1.75, .42, .5), .42, .42, teinte([lin('#6d5138')])); poutre(M, (1.75, .40, .45), (1.98, 1.02, .62), .045, .045, teinte(BOIS)); boite(B['metal'], (.20, .13, .035), (1.72, .47, .43), rz(.4), FER * 1.6, b=.01)
    B.mur((2.7, 1.8, 1.1), (0, .8, 0)); B.mur((.4, .5, .4), (1.75, .2, .5)); return B
def jarres():
    """jarres et pots de fleurs groupés"""
    B = Bati(); u = B['uni']; T = [lin('#b5623c'), lin('#c67a4c'), lin('#a4553a'), lin('#4b8f8a')]
    for (x, z, e, k) in ((0, 0, 1.25, 0), (.62, .18, .85, 1), (-.50, .32, .62, 3), (.18, .62, .55, 2)):
        c = teinte(T[k], .06); tour(u, [(.13 * e, 0), (.21 * e, .12 * e), (.27 * e, .32 * e), (.24 * e, .52 * e), (.15 * e, .63 * e), (.17 * e, .70 * e), (.20 * e, .73 * e), (.15 * e, .74 * e), (.12 * e, .64 * e), (0, .62 * e)], [c * .7, c * .9, c, c * 1.05, c * .9, c * 1.2, c * 1.3, c, c * .4, TER_ if False else c * .25], 14, (x, 0, z)); tour(u, [(.268 * e, .30 * e), (.275 * e, .33 * e), (.262 * e, .37 * e)], CREME[0], 14, (x, 0, z))
        if k:
            for q in range(9): a = q * 2.4; carte(B['jardin'], np.array([x + .10 * e * math.cos(a), .86 * e + .12 * (q % 3), z + .10 * e * math.sin(a)]), np.array([math.cos(a), 0, math.sin(a)]), norm(np.array([-.3 * math.sin(a), -1., .3 * math.cos(a)])), .24 * e + .06, [14, 0, 12, 13][k], np.array([1., 1, 1]) if k != 1 else lin('#5f9a3e'), np.array([0, 1., 0]))
    B.mur((1.2, .8, .8), (.05, .3, .2)); return B
def puits_fleurs():
    B = Bati(); M = B['bois']; boite(M, (1.5, .42, .45), (0, .2, 0), ID, teinte(SARCELLE), b=.03); boite(B['uni'], (1.38, .05, .34), (0, .41, 0), ID, lin('#4a3222'), b=.01)
    for q in range(14): carte(B['jardin'], np.array([-.62 + q * .095, .60 + .05 * math.sin(q * 2), .08 * math.sin(q * 3)]), np.array([math.cos(q), 0, math.sin(q)]), np.array([0, -1., 0]), .24, [14, 12, 13][q % 3], np.array([1., 1, 1]), np.array([0, 1., 0]))
    B.mur((1.5, .5, .45), (0, .2, 0)); return B

def dallage():
    """grandes dalles plates autour du puits, et une allée vers la taverne"""
    B = Bati(); r = np.random.default_rng(3); c = [lin('#a59c88'), lin('#8f8d84'), lin('#b5a98f'), lin('#7f827f')]
    def dalle(p, a, l, w):
        n = 7; q = np.arange(n) / n * 2 * np.pi + r.random(n) * .35; P = np.c_[np.cos(q) * l * (.86 + .2 * r.random(n)), np.sin(q) * w * (.86 + .2 * r.random(n))]; R = ry(a); T = np.array([R @ [x, 0, z] for x, z in P]) + p; h = .045 + .03 * r.random(); co = teinte(c, .1, r); k = np.array([0, h, 0]); ce = p + k * 1.1; H = p + (T - p) * .90 + k; V = [ce] + list(H) + list(T + k * .45) + list(T - [0, .12, 0]); F = []
        for i in range(n): j = (i + 1) % n; F += [(0, 1 + j, 1 + i), (1 + i, 1 + j, 1 + n + i), (1 + j, 1 + n + j, 1 + n + i), (1 + n + i, 1 + n + j, 1 + 2 * n + i), (1 + n + j, 1 + 2 * n + j, 1 + 2 * n + i)]
        V = np.array(V); F = np.array(F); f = np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][2]] - V[F[0][0]]); F = F if f[1] > 0 else F[:, ::-1]; C = np.vstack([[co]] + [[co]] * n + [[np.minimum(co * 1.25, 1)]] * n + [[co * .6]] * n); B['pierre'].ajouter(V, F, None, C, np.r_[1., np.ones(n), np.full(n, .85), np.full(n, .5)])
    for k, (ra, n) in enumerate(((1.75, 11), (2.65, 15), (3.55, 19), (4.45, 22))):
        for i in range(n):
            if k == 3 and r.random() < .35: continue
            a = (i + .5 * (k % 2) + .12 * r.random()) / n * 2 * math.pi; dalle(np.array([math.cos(a) * ra, 0, math.sin(a) * ra]), -a + math.pi / 2, ra * math.pi / n * 1.02, .47)
    return B
def panneau():
    B = Bati(); M = B['bois']; poutre(M, (0, -.5, 0), (.04, 2.3, 0), .15, .15, teinte(POUTRE), ref=(0, 0, 1)); B.mur((.16, 2.2, .16), (0, 1.1, 0)); return B

if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    pl = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quai.json'))); zf, hf = pl['z'], pl['h']
    E = Export()
    noms = sys.argv[1:] or None
    liste = [('taverne', taverne, 2.6), ('maison_a', maison_a, 1.4), ('maison_b', maison_b, 1.4), ('maison_c', maison_c, 1.4), ('puits', puits, .8), ('vigie', vigie, 1.), ('quai', lambda: quai(lambda z: float(np.interp(z, zf, hf)), pl['L'], pl['Y']), .8), ('pont', lambda: pont(pl['pont']), .8), ('lampadaire', lampadaire, .5), ('etal_0', lambda: etal(0), .8), ('etal_1', lambda: etal(1), .8), ('charrette', charrette, .6), ('tonneaux', tas_tonneaux, .6), ('caisses', caisses, .6), ('canon', canon, .6), ('ancre', ancre, .6), ('banc', rangee_bancs, .5), ('feu', feu, .5), ('filets', filets, .6), ('panneau', panneau, .5), ('cloture', cloture, .5), ('jardinet_0', lambda: jardinet(0), .5), ('jardinet_1', lambda: jardinet(1), .5), ('jardinet_2', lambda: jardinet(2), .5), ('buches', buches, .5), ('jarres', jarres, .5), ('puits_fleurs', puits_fleurs, .5), ('dallage', dallage, .2)]
    global_ = {n: (f, p) for n, f, p in liste}
    def fabriquer(n):
        f, p = global_[n]; b = f(); d = getattr(b, 'dedans', None); b.ombrer(p, .85, 14)
        if d: ext = [(t['p'], t['f']) for k, m in b.m.items() if k != 'verre' for t in [m.tab()]]; d.ombrer(1.6, .8, 14, False, ext)
        return b
    import multiprocessing as mp
    with ProcessPoolExecutor(4, mp_context=mp.get_context('fork')) as ex: bats = list(ex.map(fabriquer, [l[0] for l in liste]))
    for (n, _, _), b in zip(liste, bats):
        d = getattr(b, 'dedans', None); print(n, sum(m.nb() for m in b.m.values()), sum(m.nb() for m in d.m.values()) if d else ''); b.exporter(E, n)
        if d: d.exporter(E, n + '_dedans')
    E.ecrire('village')
