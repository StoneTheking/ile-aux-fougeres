"""Habitants de l'île : sculpture par champs de distance, vêtements en volumes séparés, squelette commun à 18 os."""
import sys; from commun import *
PEAU = dict(clair=lin('#e0a37c'), hale=lin('#c98a5e'), brun=lin('#8e5b3a'), fonce=lin('#6b4229'), rose=lin('#e3a488')); FER = lin('#5a5b63'); LAITON = lin('#d2a04a'); CUIR = lin('#5b3a26'); BLANCO = lin('#f4efe2')
def cote_os(e, t=1.):
    """positions au repos ; e : largeur d'épaules"""
    x = .195 * e; O = [('bassin', None, (0, .95, 0)), ('torse', 'bassin', (0, 1.06, 0)), ('poitrine', 'torse', (0, 1.22, 0)), ('cou', 'poitrine', (0, 1.47, -.01)), ('tete', 'cou', (0, 1.555, 0)), ('machoire', 'tete', (0, 1.615, .005))]
    for s, n in ((1, 'G'), (-1, 'D')): O += [('bras' + n, 'poitrine', (s * x, 1.41, -.01)), ('avant' + n, 'bras' + n, (s * (x + .125), 1.165, -.015)), ('main' + n, 'avant' + n, (s * (x + .215), .945, .035)), ('cuisse' + n, 'bassin', (s * .092, .92, 0)), ('tibia' + n, 'cuisse' + n, (s * .108, .50, .005)), ('pied' + n, 'tibia' + n, (s * .115, .095, -.01))]
    return O
def poids(v, e, tete=None):
    P = {n: np.array(p, float) for n, _, p in cote_os(e)}; N_ = [n for n, _, _ in cote_os(e)]
    seg = [(P['bassin'] - [.05, .03, 0], P['bassin'] + [.05, 0, 0], .13), (P['torse'], P['torse'] + [0, .10, 0], .13), (P['poitrine'], P['poitrine'] + [0, .20, 0], .15), (P['cou'], P['cou'] + [0, .05, 0], .05), (P['tete'] + [0, .03, 0], P['tete'] + [0, .22, 0], .09), None]
    for s, n in ((1, 'G'), (-1, 'D')): seg += [(P['bras' + n] + [s * .02, -.03, 0], P['avant' + n], .055), (P['avant' + n], P['main' + n], .045), (P['main' + n], P['main' + n] + [s * .05, -.13, .03], .04), (P['cuisse' + n] - [0, .06, 0], P['tibia' + n], .075), (P['tibia' + n], P['pied' + n], .055), (P['pied' + n] - [0, .04, 0], P['pied' + n] + [0, -.05, .12], .05)]
    k = [i for i, q in enumerate(seg) if q]; j, w = poids_os(v, [seg[i] for i in k], .022); return np.array(k)[j], w
def raide(v, i): return np.tile([i, 0, 0, 0], (len(v), 1)), np.tile([1., 0, 0, 0], (len(v), 1))
def plis(a=.004, f=26.): return lambda G: a * (np.sin(G[..., 1] * f + 9 * fbm3(G * 5, 2)) * .5 + (fbm3(G * 9, 2) - .5) * 1.6)

class Perso:
    def __init__(s, nom, **k):
        d = dict(peau='hale', taille=1., epaules=1., ventre=0., tete=1.10, largeur=1., machoire=1., nez=1., nezlong=0., cheveux=lin('#5a3a22'), haut=lin('#e8dcc0'), bas=lin('#4a5570'), bottes=CUIR, manches=.62, yeux=lin('#4c7a8a'), femme=0., age=0., bouche=0.); d.update(k); s.nom = nom; s.__dict__.update(d); s.m = {}; s.p = PEAU[s.peau] if isinstance(s.peau, str) else s.peau; s.T0 = np.array([0, 1.655, 0]); s.noms = [n for n, _, _ in cote_os(s.epaules)]
    def aj(s, mat, M, os=None, poidsf=None):
        t = M.tab() if isinstance(M, Maille) else M; v = t['p']
        if os is not None: j, w = raide(v, s.noms.index(os))
        elif poidsf: j, w = poidsf(v)
        else: j, w = poids(v, s.epaules)
        t = dict(t, j=j, w=w); s.m.setdefault(mat, Maille()).ajouter(t['p'], t['f'], t['n'], t['c'][:, :3], t['c'][:, 3], t['u'], j, w); return s
    def h(s, p): return s.T0 + np.asarray(p, float) * s.tete      # point du repère de la tête
    def corps(s):
        e, V, fem = s.epaules, s.ventre, s.femme; S = Sculpture(); H, B, x = s.haut, s.bas, .195 * e; P = {n: np.array(p, float) for n, _, p in cote_os(e)}
        S.oeuf((0, .955, -.005), (.150 + .035 * V + .012 * fem, .115, .118 + .03 * V), B, .03).oeuf((0, 1.085, .008 + .045 * V), (.138 + .075 * V - .016 * fem, .150, .108 + .105 * V), H, .05).oeuf((0, 1.275, -.004), (.168 * e, .185, .122 + .02 * V), H, .06).cone((-x * .84, 1.405, -.012), (x * .84, 1.405, -.012), .066, .066, H, .05)
        if fem: [S.oeuf((q * .068, 1.275, .085), (.062, .062, .052), H, .04) for q in (-1, 1)]
        S.cone((0, 1.42, -.012), (0, 1.60, -.002), .058 * (1 - .12 * fem), .052 * (1 - .12 * fem), s.p, .03)
        for q, n in ((1, 'G'), (-1, 'D')):
            a, b, c = P['bras' + n], P['avant' + n], P['main' + n]; m = s.manches; S.cone(a, b, .064 * (1 - .15 * fem), .050 * (1 - .1 * fem), H, .035); d = norm(c - b)
            if m >= 1: S.cone(b, c - d * .01, .053, .046, H, .03).anneau(c - d * .02, .040, .013, H * 1.12, .01, base_(d))
            else: k = b + (c - b) * m; S.cone(b, k, .054, .050, H, .02).cone(b, c + d * .015, .043 * (1 - .1 * fem), .030 * (1 - .1 * fem), s.p, .012); [S.anneau(k - d * z, .043, .0135, H * (1.10 + .06 * i), .008, base_(d)) for i, z in enumerate((0, .026))]
            if n == getattr(s, 'jambebois', ''): S.cone(P['cuisse' + n] + [0, 0, 0], P['tibia' + n] + [0, .02, 0], .090, .070, B, .04).cone(P['tibia' + n] + [0, .02, 0], P['tibia' + n] - [0, .05, 0], .074, .076, CUIR, .008); continue
            S.cone(P['cuisse' + n] + [0, .01, 0], P['tibia' + n], .092 + .012 * V, .066, B, .04).cone(P['tibia' + n], P['pied' + n] + [0, .06, 0], .066, .056, B, .03)
            bo = s.bottes; yb = getattr(s, 'hautbottes', .34); S.cone((q * .110, yb, 0), (q * .115, .10, -.01), .073, .056, bo, .008).anneau((q * .110, yb, 0), .060, .017, bo * 1.35, .008).cone((q * .116, .066, -.030), (q * .128, .052, .125), .057, .050, bo, .03).cone((q * .116, .016, -.045), (q * .130, .016, .135), .046, .043, bo * .5, .004)
        S.libre(lambda p: p[..., 1] - .004, (-.4, -.2, -.3), (.4, .004, .3), None, .001, '-'); M = S.mailler(.0155, 4600, plis(.0035), 1, .5); s.aj('peau_', dict(M.tab())) if False else s.separer(M)
    def separer(s, M, os=None, poidsf=None):
        """la peau et le tissu n'ont pas la même matière : on trie les triangles par couleur"""
        t = M.tab(); d = np.linalg.norm(t['c'][:, :3] / np.maximum(t['c'][:, :3].sum(1, keepdims=True), 1e-6) - s.p / s.p.sum(), axis=1) + np.abs(t['c'][:, :3].sum(1) / s.p.sum() - 1) * .12; k = (d[t['f']].mean(1) < .055)
        for mat, sel in (('peau', k), ('tissu', ~k)):
            f = t['f'][sel]; 
            if not len(f): continue
            u, inv = np.unique(f, return_inverse=True); s.aj(mat, dict(p=t['p'][u], n=t['n'][u], c=t['c'][u], u=t['u'][u], f=inv.reshape(-1, 3)), os, poidsf)
    def main(s, n, prise=.55):
        """main détendue, doigts épais et effilés"""
        q = 1 if n == 'G' else -1; P = {a: np.array(p, float) for a, _, p in cote_os(s.epaules)}; c = P['main' + n]; b = P['avant' + n]; y = norm(c - b); x0 = np.array([0, 0, 1.]); x = norm(x0 - y * (x0 @ y)); z = np.cross(x, y) * q; R = np.stack([x, y, z], 1); S = Sculpture(); g = 1.08 * (1 - .13 * s.femme); L = lambda a: c + R @ (np.array(a) * g); p = s.p   # x : vers le pouce, y : vers les doigts, z : vers la paume
        S.cone(L((0, -.02, 0)), L((0, .02, 0)), .030 * g, .032 * g, p, .015).pave(L((.002, .052, .0)), np.array([.074, .078, .036]) * g, .014, p * 1.02, .015, R)
        for i, (xx, l) in enumerate(((.029, .070), (.010, .078), (-.010, .073), (-.029, .058))):
            a = L((xx, .086, .002)); f = prise * (.85 + .12 * i); b1 = a + R @ np.array([0, math.cos(f * .8), math.sin(f * .8)]) * l * .45 * g; b2 = b1 + R @ np.array([0, math.cos(f * 1.9), math.sin(f * 1.9)]) * l * .33 * g; b3 = b2 + R @ np.array([0, math.cos(f * 2.7), math.sin(f * 2.7)]) * l * .24 * g; S.cone(a, b1, .0118 * g, .0112 * g, p, .006).cone(b1, b2, .0112 * g, .0100 * g, p * 1.03, .004).cone(b2, b3, .0100 * g, .0082 * g, p * 1.05, .004)
        a = L((.030, .022, .010)); b1 = L((.056, .052, .020)); b2 = L((.060, .080, .028)); S.cone(a, b1, .0165 * g, .0135 * g, p, .010).cone(b1, b2, .0130 * g, .0100 * g, p * 1.04, .005); M = S.mailler(.0055, 1000, None, 0, .12); s.aj('peau', M, 'main' + n); return R, c
    def visage(s):
        S = Sculpture(); p, h, L, J, N, t = s.p, s.h, s.largeur, s.machoire, s.nez, s.tete; o = lambda c, r, col=p, k=.02, op='+', R=ID: S.oeuf(h(c), np.array(r) * t, col, k * t, R, op); co = lambda a, b, ra, rb, col=p, k=.012, op='+': S.cone(h(a), h(b), ra * t, rb * t, col, k * t, op); rou = np.clip(p * [1.18, .82, .80], 0, 1)
        o((0, .035, -.014), (.086 * L, .100, .104)); o((0, -.020, .014), (.075 * L, .108, .086)); o((0, -.080, .028), (.058 * L * J, .044, .060), k=.03); o((0, -.112, .064), (.028 * J, .020, .022), k=.022)
        for q in (-1, 1):
            o((q * .046 * L, -.022, .066), (.027, .021, .024), np.clip(p * [1.10, .93, .90], 0, 1), .022); o((q * .036 * L, .012, .101), (.0215, .0135, .020), None, .012, '-')
            R = rz(-q * .15) @ ry(q * .35); o((q * .088 * L, -.004, -.004), (.011, .031, .020), rou, .008, '+', R); o((q * .096 * L, -.002, .002), (.008, .020, .011), None, .006, '-', R)
            co((q * .054 * L, .034 - .006 * s.age, .078), (q * .014, .034 + .004 * s.age, .096), .0125 * (1 + .25 * (1 - s.femme)), .0120, k=.014)
            co((q * .055 * L, .008, .082), (q * .044 * L, .0185, .0925), .0045, .0052, p * .93, .003); co((q * .044 * L, .0185, .0925), (q * .026 * L, .0195, .0965), .0052, .0050, p * .93, .003); co((q * .026 * L, .0195, .0965), (q * .0165 * L, .0085, .092), .0050, .004, p * .93, .003); co((q * .052 * L, .001, .086), (q * .034 * L, -.0065, .0945), .0040, .0046, p * .96, .004); co((q * .034 * L, -.0065, .0945), (q * .019 * L, .001, .093), .0046, .0038, p * .96, .004)
            if s.age > .3: co((q * .046 * L, -.015, .084), (q * .024, -.018, .093), .0016, .0016, None, .005, '-'); co((q * .024 * N, -.030, .098), (q * .034, -.062, .086), .0020, .0020, None, .007, '-')
        nl = s.nezlong; co((0, .026, .092), (0, -.020, .116 + .012 * (N - 1) + .010 * nl), .0085 * N, .0125 * N, k=.010); o((0, -.028 - .008 * nl, .119 + .016 * (N - 1) + .010 * nl), (.0165 * N, .0140 * N, .0165 * N), rou * [1.0, 1.05, 1.05], .008)
        for q in (-1, 1): o((q * .0145 * N, -.033, .106), (.0100 * N, .0088 * N, .0125 * N), rou, .006); o((q * .0085 * N, -.0425, .112), (.0040, .0035, .0050), p * .4, .003, '-')
        lev = np.clip(p * ([1.02, .66, .64] if not s.femme else [1.12, .56, .56]), 0, 1); co((-.023, -.0590, .090), (0, -.0555, .0985), .0055, .0062, lev, .006); co((0, -.0555, .0985), (.023, -.0590, .090), .0062, .0055, lev, .006); co((-.021, -.0705, .089), (.021, -.0705, .089), .0068, .0068, lev, .008); o((0, -.0705, .092), (.017, .0070, .008), lev, .005)
        S.pave(h((0, -.0640, .100)), np.array([.047, .0030, .050]) * t, .001, p * .22, .0022, ID, '-'); S.l[-1] = S.l[-1][:3] + (None,) + S.l[-1][4:]
        co((0, -.09, -.02), (0, -.17, -.012), .050 * (1 - .12 * s.femme), .052 * (1 - .12 * s.femme), k=.03)
        M = S.mailler(.0062, 5200, None, 0, .10); tb = M.tab(); q = (tb['p'] - s.T0) / t; bo = (np.abs(q[:, 0]) < .022) & (np.abs(q[:, 1] + .0640) < .0022) & (q[:, 2] < .094) & (q[:, 2] > .05); tb['c'][bo, :3] = p * .15
        jw = lisse(-.0630, -.0655, q[:, 1]) * lisse(-.03, .03, q[:, 2]) * (1 - lisse(-.128, -.150, q[:, 1])); it, ij, ic = s.noms.index('tete'), s.noms.index('machoire'), s.noms.index('cou'); cw = lisse(-.105, -.165, q[:, 1]) * lisse(.06, .0, q[:, 2]) ; j = np.tile([it, ij, ic, 0], (len(q), 1)); w = np.c_[(1 - jw) * (1 - cw), jw * (1 - cw), cw, np.zeros(len(q))]; s.m.setdefault('peau', Maille()).ajouter(tb['p'], tb['f'], tb['n'], tb['c'][:, :3], tb['c'][:, 3], tb['u'], j, w)
        # yeux : globe, iris, pupille, reflet
        U = Maille(); r = .0165 * t
        for q in (-1, 1):
            if getattr(s, 'cacheoeil', 0) == q: continue
            c = h((q * .0345 * L, .0065, .0805)); boule(U, r, c, BLANCO, 14, 10); d = norm(np.array([q * .06, -.02, 1.])); Rb = base_(d)
            for rr, dz, cc in ((.0092, .0142, s.yeux * .55), (.0080, .0150, s.yeux), (.0045, .0160, lin('#15110f'))): tour(U, [(rr * t, dz * t), (rr * .6 * t, (dz + .0014) * t), (0, (dz + .0018) * t)], cc, 14, c, Rb)
            boule(U, .0021 * t, c + Rb @ np.array([-.0035, .0172, 0]) * t + np.array([.003, .0035, 0]) * t, lin('#ffffff'), 6, 4)
        s.aj('uni', U, 'tete'); s.axe_yeux = h((0, .0065, .0805)); s.pau = Maille()
        for q in (-1, 1):
            if getattr(s, 'cacheoeil', 0) == q: continue
            c = np.array([q * .0345 * L * t, 0, 0]); a = np.linspace(0, math.pi, 9); P, F = [], []
            for i in range(5):
                b = -.06 - i / 4 * 1.55; ro = r * 1.075
                for k in a: P.append(c + ro * np.array([math.cos(k), math.sin(k) * -math.sin(b), math.sin(k) * math.cos(b)]))
            for i in range(4):
                for k in range(8): a_ = i * 9 + k; F += [(a_, a_ + 1, a_ + 9), (a_ + 1, a_ + 10, a_ + 9)]
            P = np.array(P); s.pau.ajouter(P, F, norm(P - c), p * .92)
        # sourcils
        Sb = Sculpture(); ep = getattr(s, 'sourcils', 1.); cs = getattr(s, 'csourcils', s.cheveux)
        for q in (-1, 1): Sb.cone(h((q * .058 * L, .036, .083)), h((q * .036 * L, .0475, .0985)), .0045 * ep * t, .0068 * ep * t, cs, .004).cone(h((q * .036 * L, .0475, .0985)), h((q * .012 * L, .040, .1045)), .0068 * ep * t, .0062 * ep * t, cs, .004)
        s.aj('tissu', Sb.mailler(.0040, 420, lambda G: .0012 * np.sin(G[..., 0] * 900), 0, 0), 'tete')
    def poils(s, S, cible=1600, strie=.004, f=150., pas=.0075, os='tete', mach=False, axe=0):
        """cheveux et barbes : mèches striées"""
        M = S.mailler(pas, cible, lambda G: strie * np.sin(G[..., axe] * f + 7 * fbm3(G * 11, 2)) + strie * .6 * np.sin(G[..., axe] * f * .43 + G[..., 1] * 20), 0, .12)
        if mach:
            t = M.tab(); q = (t['p'] - s.T0) / s.tete; it, ij, ip = s.noms.index('tete'), s.noms.index('machoire'), s.noms.index('poitrine'); jw = lisse(-.056, -.068, q[:, 1]); pw = lisse(-.17, -.40, q[:, 1]) * .55; j = np.tile([it, ij, ip, 0], (len(q), 1)); w = np.c_[(1 - jw), jw * (1 - pw), jw * pw, 0 * jw]; s.m.setdefault('tissu', Maille()).ajouter(t['p'], t['f'], t['n'], t['c'][:, :3], t['c'][:, 3], t['u'], j, w)
        else: s.aj('tissu', M, os)
    def barbe(s, long=.10, large=1., col=None, moustache=1., k=1.):
        col = s.cheveux if col is None else col; S = Sculpture(); h, t, L = s.h, s.tete, s.largeur; J = s.machoire; c = lambda a, b, ra, rb, kk=.014, cc=col: S.cone(h(a), h(b), ra * t, rb * t, cc, kk * t)
        if long > 0:
            for q in (-1, 1): c((q * .080 * L, .000, .012), (q * .068 * L * J, -.075, .040), .011, .020); c((q * .068 * L * J, -.075, .040), (q * .030, -.105, .078), .021, .022)
            n = 7
            for i in range(n):
                u = (i / (n - 1) - .5) * 2; x = u * .050 * J * large; l = long * (1 - .45 * u * u) * (.9 + .2 * ((i * 7) % 3) / 2); z = .078 - .045 * u * u; c((x, -.098, z), (x * 1.15, -.110 - l * .55, z + .012), .021, .020 * large); c((x * 1.15, -.110 - l * .55, z + .012), (x * .75, -.112 - l, z - .002 + .012 * (i % 2)), .020 * large, .005, .010, col * (1.1 if i % 2 else .92))
        if moustache:
            for q in (-1, 1): c((q * .006, -.0465, .108), (q * .028, -.0510, .101), .0085 * moustache, .0100 * moustache, .006, col * 1.08); c((q * .028, -.0510, .101), (q * .050 * moustache, -.064 + .016 * getattr(s, 'crocs', 0), .082), .0100 * moustache, .0035, .006, col * 1.08)
            if long <= 0 or True: pass
        # fente de la bouche laissée libre
        S.oeuf(h((0, -.0640, .112)), np.array([.021, .0075, .040]) * t, None, .004 * t, ID, '-'); s.poils(S, 1900 if long > 0 else 500, .0028, 260., .0062, mach=True)
    def cheveu(s, style, col=None):
        col = s.cheveux if col is None else col; S = Sculpture(); h, t, L = s.h, s.tete, s.largeur; o = lambda c, r, k=.02, op='+', cc=col: S.oeuf(h(c), np.array(r) * t, cc if op == '+' else None, k * t, ID, op); c = lambda a, b, ra, rb, k=.012, cc=col: S.cone(h(a), h(b), ra * t, rb * t, cc, k * t)
        if style != 'chauve': o((0, .046, -.022), (.096 * L, .104, .112)); S.pave(h((0, -.045, .095)), np.array([.30, .175, .12]) * t, .03 * t, None, .012 * t, rx(-.12), '-')
        if style == 'court': [c((q * .088 * L, .02, .020), (q * .084 * L, -.030, .018), .013, .007) for q in (-1, 1)]; o((0, -.02, -.070), (.080 * L, .070, .050))
        if style == 'milong':
            for q in (-1, 1): [c((q * .086 * L, .03, -.01 - .03 * i), (q * (.098 + .006 * i) * L, -.085 - .02 * i, -.004 - .036 * i), .020, .014) for i in range(3)]
            o((0, -.05, -.080), (.086 * L, .105, .045))
        if style == 'tresse':
            o((0, -.01, -.075), (.085 * L, .085, .050)); [c((q * .088 * L, .036, .030), (q * .090 * L, -.060, .036), .010, .004, cc=col * 1.12) for q in (-1, 1)]; [o((.030 * math.sin(i * 1.0) * (.4) + .055 * lisse(0, 3, i), -.085 - .038 * i, -.088 + .010 * min(i, 4) + (.02 if i > 4 else 0)), (.024 - .0012 * i, .026, .022 - .001 * i), .004, cc=col * (1.12 if i % 2 else .95)) for i in range(9)]
        if style == 'chignon': o((0, -.01, -.070), (.085 * L, .080, .052)); o((0, .145, -.050), (.055, .048, .055), .006); o((0, .104, -.050), (.032, .02, .032), .004, cc=lin('#3f8c86')); [c((q * .086 * L, .036, .034), (q * .092 * L, -.050, .040), .009, .003) for q in (-1, 1)]
        if style == 'savant':
            S.oeuf(h((0, .115, .01)), np.array([.070, .09, .115]) * t, None, .02 * t, ID, '-')
            for q in (-1, 1): [c((q * .085 * L, .010 + .030 * i, -.02 - .02 * i), (q * (.150 + .012 * (i % 2)) * L, .018 + .052 * i, -.040 - .024 * i), .028, .008, .012, col * (1. + .08 * (i % 2))) for i in range(4)]
        if style == 'frise':
            r = np.random.default_rng(4)
            for i in range(60):
                d = norm(r.normal(size=3)); 
                if d[1] < -.35 or (d[2] > .35 and d[1] < .45): continue
                o(d * [.094 * L, .100, .104] + [0, .046, -.016], (.027, .027, .027), .006, cc=col * (.85 + .3 * r.random()))
        s.poils(S, 2000, .0024 if style != 'frise' else .0008, 210., .0075)

def base_(d): y = norm(d); x = norm(np.cross(y, [0, 0, 1]) if abs(y[2]) < .9 else np.cross(y, [1, 0, 0])); return np.stack([x, y, np.cross(x, y)], 1)
# ------------------------------------------------------------------ vêtements et accessoires
def gilet(P, col, bas=.93, ouvert=.055, col2=None, long=0., k=.014, manches=False, revers=True):
    """gilet ou manteau : volume autour du torse, fendu devant, pans évasés"""
    e, V, fem = P.epaules, P.ventre, P.femme; S = Sculpture(); x = .195 * e; col2 = col * 1.35 if col2 is None else col2
    S.oeuf((0, 1.085, .004 + .045 * V), (.152 + .075 * V - .014 * fem, .158, .122 + .105 * V), col, .05).oeuf((0, 1.275, -.006), (.182 * e, .180, .136 + .02 * V), col, .05).cone((-x * .84, 1.400, -.012), (x * .84, 1.400, -.012), .078, .078, col, .04)
    if fem: [S.oeuf((q * .068, 1.275, .088), (.070, .068, .058), col, .04) for q in (-1, 1)]
    if long: 
        for q in (-1, 1): S.cone((q * .075, .97, -.02), (q * (.125 + .02 * V), .97 - long, -.035), .118 + .03 * V, .125 + .04 * long, col, .05)
        S.cone((0, .97, -.045), (0, .97 - long, -.07), .115, .13, col, .05)
    else: S.oeuf((0, .985, -.002), (.160 + .05 * V, .09, .128 + .05 * V), col, .04)
    S.cone((0, 1.50, -.02), (0, 1.70, .0), .083, .10, None, .008, '-'); S.pave((0, bas - long - .2, 0), (1.2, .4, 1.2), .001, None, .003, ID, '-')
    yo = 1.42; S.libre(lambda p: (np.abs(p[..., 0]) - ouvert * (.35 + 1.0 * np.clip((p[..., 1] - 1.02) / .40, 0, 1) + .9 * np.clip((1.0 - p[..., 1]) / .4, 0, 1))) * .8, (-.25, .3, .04), (.25, 1.6, .5), None, .004, '-')
    if revers: 
        for q in (-1, 1): S.cone((q * ouvert * .5, 1.06, .128 + .115 * V), (q * ouvert * 1.35, 1.40, .100 + .02 * V), .010, .016, col2, .006).cone((q * ouvert * 1.35, 1.40, .100 + .02 * V), (q * .085, 1.47, -.02), .016, .014, col2, .006)
        S.cone((-.085, 1.475, -.02), (.085, 1.475, -.02), .001, .001, col2, .02)
    if manches:
        Q = {n: np.array(p, float) for n, _, p in cote_os(e)}
        for n in 'GD': a, b, c = Q['bras' + n], Q['avant' + n], Q['main' + n]; d = norm(c - b); S.cone(a, b, .076, .062, col, .04).cone(b, c - d * .035, .063, .060, col, .02).cone(c - d * .085, c - d * .030, .066, .072, col2, .006)
    M = S.mailler(.0150, 2600 if not long else 3400, plis(.003, 20), 1, .4); P.aj('tissu', M)
def ceinture(P, col=CUIR, y=1.005, boucle=LAITON, foulard=None):
    V, fem = P.ventre, P.femme; S = Sculpture(); rx_, rz_ = .152 + .055 * V - .004 * fem, .125 + .070 * V; f = lambda p: (np.maximum(np.abs(np.hypot(p[..., 0] / rx_, (p[..., 2] - .02 * V) / rz_) - 1) * rz_ - .012, np.abs(p[..., 1] - y + .10 * V * p[..., 2]) - (.030 if foulard is None else .045)))
    S.libre(f, (-.3, y - .08, -.3), (.3, y + .08, .3), col if foulard is None else foulard, .004); 
    if foulard is not None: S.cone((rx_ * .8, y - .02, .08), (rx_ * .95, y - .22, .11), .026, .034, foulard * .92, .01).cone((rx_ * .72, y - .02, .10), (rx_ * .70, y - .27, .13), .022, .032, foulard * 1.05, .008)
    P.aj('tissu', S.mailler(.0085, 700, None, 0, .2))
    if foulard is None: M = Maille(); z = rz_ + .02 * V + .016; [boite(M, t, (dx, y - .10 * V * z + dy, z), ID, boucle, b=.004) for t, dx, dy in (((.066, .012, .012), 0, .026), ((.066, .012, .012), 0, -.026), ((.012, .062, .012), .030, 0), ((.012, .062, .012), -.030, 0))]; P.aj('metal', M, 'torse')
def tablier(P, col):
    V = P.ventre; S = Sculpture(); S.oeuf((0, 1.085, .008 + .045 * V), (.152 + .075 * V, .158, .122 + .105 * V), col, .05).oeuf((0, 1.25, .0), (.150, .16, .142 + .02 * V), col, .05).cone((0, 1.0, .02), (0, .60, .050), .160 + .03 * V, .222 + .03 * V, col, .05).pave((0, 1.0, -.27), (1., 1.6, .50), .001, None, .004, ID, '-').pave((0, 1.48, 0), (1, .22, 1), .001, None, .004, ID, '-').pave((0, .47, 0), (1, .24, 1), .001, None, .004, ID, '-')
    [S.pave((q * .30, 1.32, 0), (.40, .30, 1), .01, None, .01, ID, '-') for q in (-1, 1)]; P.aj('tissu', S.mailler(.0135, 1500, plis(.003, 14), 1, .3)); T = Maille(); [tube(T, [(q * .075, 1.36, .135), (q * .080, 1.46, .06), (q * .062, 1.50, -.05)], .008, col * .8, 5) for q in (-1, 1)]; P.aj('tissu', T, 'poitrine')
def jupe(P, col, bas=.42, ourlet=None):
    S = Sculpture(); S.cone((0, .99, 0), (0, bas, .0), .145, .27, col, .02).pave((0, bas - .2, 0), (1.2, .4, 1.2), .001, None, .004, ID, '-').pave((0, 1.14, 0), (1, .26, 1), .001, None, .01, ID, '-'); S.cone((0, .90, 0), (0, bas - .06, 0), .10, .235, None, .004, '-')
    if ourlet is not None: S.libre(lambda p: np.maximum(np.abs(np.hypot(p[..., 0], p[..., 2]) - .268 + .01) - .012, np.abs(p[..., 1] - bas - .035) - .03), (-.35, bas - .02, -.35), (.35, bas + .1, .35), ourlet, .004)
    def bru(G): a = np.arctan2(G[..., 2], G[..., 0]); return .016 * np.sin(a * 11 + 1.5 * np.sin(G[..., 1] * 5)) * np.clip((1.0 - G[..., 1]) / .5, 0, 1)
    P.aj('tissu', S.mailler(.0145, 1900, bru, 1, .4))
def echarpe(P, col, pan=True):
    S = Sculpture(); S.anneau((0, 1.475, .002), .078, .030, col, .01, rx(.12)).anneau((0, 1.505, .006), .070, .022, col * 1.15, .008, rx(.2) @ rz(.1))
    if pan: S.cone((.05, 1.46, .09), (.085, 1.27, .135), .030, .036, col, .01).cone((.075, 1.45, .08), (.13, 1.31, .115), .026, .032, col * .9, .008)
    P.aj('tissu', S.mailler(.0095, 1200, plis(.0035, 60), 0, .2), 'poitrine')
def bandana(P, col, pts=None):
    t, h, L = P.tete, P.h, P.largeur; S = Sculpture(); S.oeuf(h((0, .050, -.018)), np.array([.099 * L, .104, .118]) * t, col, .01).pave(h((0, -.055, .02)), np.array([.4, .20, .5]) * t, .004, None, .004, rx(-.16), '-').anneau(h((0, .052, -.012)), .094 * t, .010 * t, col * 1.2, .006, rx(-.16), ovale=1.16).oeuf(h((.03, .020, -.135)), np.array([.022, .020, .018]) * t, col, .008).cone(h((.03, .02, -.135)), h((.065, -.080, -.150)), .013 * t, .022 * t, col, .008).cone(h((.02, .02, -.135)), h((.010, -.100, -.155)), .013 * t, .022 * t, col * .9, .006); M = S.mailler(.0078, 1500, plis(.0022, 70), 0, .15)
    if pts is not None: tb = M.tab(); q = (tb['p'] - P.T0) / t * 38; g = np.sin(q[:, 0] * 2.1) * np.sin(q[:, 1] * 2.1 + 1) * np.sin(q[:, 2] * 2.1); tb['c'][:, :3] = np.where((g > .55)[:, None], pts, tb['c'][:, :3]); M = tb
    P.aj('tissu', M, 'tete')
def tricorne(P, col, galon=LAITON, plume=None):
    t, h = P.tete, P.h; S = Sculpture(); S.oeuf(h((0, .115, -.015)), np.array([.104, .085, .120]) * t, col, .01).cone(h((0, .085, -.012)), h((0, .120, -.012)), .104 * t, .098 * t, col, .02); P1 = []
    def bord(p):
        q = (p - h((0, .070, -.010))) / t; a = np.arctan2(q[..., 0], q[..., 2]); r = np.hypot(q[..., 0], q[..., 2]); lev = .5 + .5 * np.cos(3 * a); R0 = .205 - .055 * (1 - lev); y = .010 + (1 - lev) * np.clip((r - .10) / .07, 0, 1.4) * .115 + lev * np.clip((r - .10) / .1, 0, 1.2) * .012; return np.maximum(np.maximum(r - R0, .08 - r), np.abs(q[..., 1] - y) - .0085) * t * .62
    S.libre(bord, h((-.22, .03, -.24)), h((.22, .26, .22)), col, .010 * t); M = S.mailler(.0080, 2600, None, 1, .2); tb = M.tab(); q = (tb['p'] - h((0, .070, -.010))) / t; r = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 0], q[:, 2]); lev = .5 + .5 * np.cos(3 * a); b = r > (.205 - .055 * (1 - lev)) - .014; tb['c'][b, :3] = galon; P.aj('tissu', tb, 'tete')
    if plume is not None: M = Maille(); q = np.linspace(0, 1, 9)[:, None]; tube(M, h((.105, .13, .03)) + (np.c_[q * .06, q * .16 + .06 * np.sin(q * 3), -q * .24 - .02 * np.sin(q * 3)]) * t, .034 * np.sin(q[:, 0] * 2.7 + .35) * t, plume, 6); P.aj('tissu', M, 'tete')
def casquette(P, col, visiere=lin('#1c1a1c'), ancre=True):
    t, h = P.tete, P.h; S = Sculpture(); S.cone(h((0, .065, -.012)), h((0, .092, -.012)), .099 * t, .102 * t, col * .7, .004).oeuf(h((0, .125, -.018)), np.array([.128, .046, .134]) * t, col, .012).oeuf(h((0, .066, .100)), np.array([.076, .010, .060]) * t, visiere, .003, rx(.30)); P.aj('tissu', S.mailler(.0078, 1500, plis(.0016, 40), 0, .15), 'tete')
    if ancre: M = Maille(); o = h((0, .085, .094)); boule(M, np.array([.016, .018, .006]) * t, o, LAITON, 8, 6); P.aj('metal', M, 'tete')
def bonnet(P, col, revers=None):
    t, h, L = P.tete, P.h, P.largeur; S = Sculpture(); S.oeuf(h((0, .070, -.020)), np.array([.103 * L, .110, .118]) * t, col, .01).oeuf(h((0, .165, -.050)), np.array([.055, .050, .055]) * t, col, .05).pave(h((0, -.055, .02)), np.array([.4, .22, .5]) * t, .004, None, .004, rx(-.14), '-').anneau(h((0, .062, -.012)), .094 * t, .017 * t, col * 1.25 if revers is None else revers, .006, rx(-.14), ovale=1.15); P.aj('tissu', S.mailler(.0080, 1700, lambda G: .0018 * np.sin(np.arctan2(G[..., 2], G[..., 0]) * 46), 0, .15), 'tete')
def chapeaupaille(P, col, ruban, bord=.215):
    t, h = P.tete, P.h; S = Sculpture(); f = lambda p: (lambda q, r: np.maximum(r - bord - .012 * np.sin(np.arctan2(q[..., 0], q[..., 2]) * 2 + 1), np.abs(q[..., 1] - .070 + .10 * np.clip(r - .11, 0, 1) - .018 * np.cos(np.arctan2(q[..., 0], q[..., 2]) * 2) * np.clip(r / .2, 0, 1)) - .006) * t * .85)((p - P.T0) / t, np.hypot((p[..., 0] - P.T0[0]) / t, (p[..., 2] - P.T0[2]) / t + .012)); S.libre(f, h((-.25, .0, -.26)), h((.25, .13, .25)), col, .006).cone(h((0, .075, -.012)), h((0, .130, -.012)), .099 * t, .090 * t, col * 1.05, .012).cone(h((0, .080, -.012)), h((0, .098, -.012)), .1035 * t, .1025 * t, ruban, .003); P.aj('tissu', S.mailler(.0080, 1900, lambda G: .0011 * np.sin(np.hypot(G[..., 0], G[..., 2]) * 420) * (G[..., 1] < P.T0[1] + .09 * t), 0, .2), 'tete')
def feutre(P, col, ruban, plume=None):
    t, h = P.tete, P.h; S = Sculpture(); f = lambda p: (lambda q, a, r: np.maximum(r - .195, np.abs(q[..., 1] - .072 - .055 * np.clip((r - .11) / .085, 0, 1) ** 1.5 * np.abs(np.sin(a)) ** 1.5 + .012 * np.clip((r - .11) / .085, 0, 1) * np.cos(a)) - .0070) * t * .75)((p - P.T0) / t, np.arctan2(p[..., 0] - P.T0[0], p[..., 2] - P.T0[2] + .012), np.hypot((p[..., 0] - P.T0[0]) / t, (p[..., 2] - P.T0[2]) / t + .012)); S.libre(f, h((-.21, .03, -.22)), h((.21, .17, .20)), col, .006).cone(h((0, .075, -.012)), h((0, .155, -.014)), .099 * t, .080 * t, col, .012).cone(h((0, .082, -.012)), h((0, .100, -.012)), .1040 * t, .1015 * t, ruban, .003).oeuf(h((0, .245, -.014)), np.array([.026, .06, .07]) * t, None, .03 * t, ID, '-'); P.aj('tissu', S.mailler(.0080, 1900, None, 1, .2), 'tete')
    if plume is not None: M = Maille(); q = np.linspace(0, 1, 9)[:, None]; tube(M, h((.100, .10, .0)) + (np.c_[q * .05, q * .20, -q * .16 - .05 * np.sin(q * 3)]) * t, .020 * np.sin(q[:, 0] * 2.7 + .35) * t, plume, 6); P.aj('tissu', M, 'tete')
def lunettes(P, col=LAITON):
    M = Maille(); t, h, L = P.tete, P.h, P.largeur; [tube(M, [h((q * .0355 * L + .0225 * math.cos(a), .004 + .0215 * math.sin(a), .1080 - .004 * abs(math.cos(a)))) for a in np.linspace(0, 2 * math.pi, 17)], .0019 * t, col, 5, bout=(False, False)) for q in (-1, 1)]; tube(M, [h((-.013, .010, .108)), h((0, .014, .113)), h((.013, .010, .108))], .0019 * t, col, 5); [tube(M, [h((q * .058 * L, .008, .104)), h((q * .088 * L, .012, .06)), h((q * .092 * L, .008, .0))], .0019 * t, col, 5) for q in (-1, 1)]; P.aj('metal', M, 'tete'); V = Maille(); [tour(V, [(.0210 * t, 0), (0, .002)], lin('#cfe8ee'), 14, h((q * .0355 * L, .004, .107)), rx(math.pi / 2)) for q in (-1, 1)]; P.aj('verre', V, 'tete')
def lunettes_atelier(P, y=.075):
    """grosses lunettes relevées sur le front"""
    M, U = Maille(), Maille(); t, h, L = P.tete, P.h, P.largeur; [tour(M, [(.030 * t, 0), (.030 * t, .022 * t), (.024 * t, .024 * t), (.024 * t, .012 * t)], LAITON, 14, h((q * .034, y, .083)), rx(math.pi / 2 - .45)) for q in (-1, 1)]; [tour(U, [(.024 * t, .014 * t), (0, .017 * t)], lin('#7fc4c9'), 14, h((q * .034, y, .083)), rx(math.pi / 2 - .45)) for q in (-1, 1)]; P.aj('metal', M, 'tete'); T = Maille(); tube(T, [h((math.sin(a) * .100 * L, y - .012 + .010 * math.cos(a), -.014 + math.cos(a) * .112)) for a in np.linspace(.45, 2 * math.pi - .45, 22)], .008 * t, CUIR, 6); P.aj('tissu', T, 'tete'); P.aj('uni', U, 'tete')
def cache(P, q):
    S = Sculpture(); t, h, L = P.tete, P.h, P.largeur; S.oeuf(h((q * .036 * L, .008, .090)), np.array([.027, .024, .013]) * t, lin('#1d1a1b'), .005); P.aj('tissu', S.mailler(.005, 260, None, 0, 0), 'tete'); T = Maille(); d = [h((q * .036 * L * math.cos(a) * 1. + math.sin(a) * 0, 0, 0)) for a in (0,)]; tube(T, [h((x, y, z)) for x, y, z in ((q * .050 * L, .018, .092), (q * .000, .062, .108), (-q * .060 * L, .080, .080), (-q * .098 * L, .070, .0), (-q * .070, .050, -.09), (q * .0, .030, -.125), (q * .075, .015, -.085), (q * .098 * L, .006, .0), (q * .078 * L, .004, .064), (q * .056 * L, .006, .088))], .0036 * t, lin('#1d1a1b'), 5); P.aj('tissu', T, 'tete')
def boucle(P, q): M = Maille(); t, h, L = P.tete, P.h, P.largeur; tube(M, [h((q * .093 * L, -.046 + .013 * math.sin(a), .0 + .013 * math.cos(a))) for a in np.linspace(0, 6.28, 13)], .0026 * t, LAITON, 5); P.aj('metal', M, 'tete')
def jambe_bois(P, n):
    q = 1 if n == 'G' else -1; B = Maille(); c = [lin('#8a6240'), lin('#a87c52')]; tour(B, [(.030, 0), (.034, .02), (.026, .06), (.030, .20), (.040, .34), (.062, .42), (.070, .46), (0, .47)], [c[0] * .6, c[0], c[1], c[1], c[0], c[1], c[0], c[0]], 12, (q * .110, 0, 0)); P.aj('tissu', B, 'tibia' + n); M = Maille(); [tour(M, [(r - .002, y), (r + .004, y + .006), (r - .002, y + .024)], FER, 12, (q * .110, 0, 0)) for y, r in ((.41, .064), (.03, .033))]; P.aj('metal', M, 'tibia' + n)
def crochet(P, n):
    q = 1 if n == 'G' else -1; O = {a: np.array(p, float) for a, _, p in cote_os(P.epaules)}; c = O['main' + n]; y = norm(c - O['avant' + n]); x = norm(np.array([0, 0, 1.]) - y * y[2]); M = Maille(); tour(M, [(.046, -.03), (.050, -.02), (.046, .03), (.02, .045), (.014, .05), (0, .05)], FER * 1.3, 12, c, base_(y)); tube(M, [c + y * (.04 + .035 + .045 * math.sin(a) + .02 * (a < -1.2)) + x * (.045 - .045 * math.cos(a) - 0) for a in np.linspace(-.9, 2.9, 14)], [.011 - .0075 * max(0, (i - 7) / 7) for i in range(14)], FER * 1.6, 7); P.aj('metal', M, 'main' + n)
def boutons(P, ys, col=LAITON, x=0.): M = Maille(); V = P.ventre; [boule(M, (.0095, .0095, .006), (x, y, .125 + .02 * (y > 1.2) + .118 * V * math.exp(-((y - 1.10) / .14) ** 2) + .003), col, 8, 5) for y in ys]; P.aj('metal', M, 'torse')
def rayures(P, *a):
    """marinière : la chemise change de matière, les bandes sont tracées dans le jeu"""
    t = P.m['tissu'].tab(); k = (np.linalg.norm(t['c'][:, :3] - P.haut, axis=1) < .20) & (t['p'][:, 1] > .8); kf = k[t['f']].mean(1) > .5; M = P.m.pop('tissu')
    for mat, sel in (('mariniere', kf), ('tissu', ~kf)): f = t['f'][sel]; u, inv = np.unique(f, return_inverse=True); c = t['c'][u]; c[:, :3] = P.haut if mat == 'mariniere' else c[:, :3]; P.aj(mat, dict(p=t['p'][u], n=t['n'][u], c=c, u=t['u'][u], f=inv.reshape(-1, 3)), None, lambda v, j=t['j'][u], w=t['w'][u]: (j, w))
    return
def _rayures(P, c1, c2, y0=.98, y1=1.46, larg=.032):
    M = P.m['tissu']
    for i, c in enumerate(M.c):
        v = M.p[i]; m = (np.linalg.norm(c[:, :3] - P.haut, axis=1) < .16 * max(P.haut.sum(), .3)) & (v[:, 1] > .8); c = c.copy(); k = ((v[:, 1] / larg) % 1 < .42) & m; c[k, :3] = c2; M.c[i] = c

def barbe_grise():
    P = Perso('barbe_grise', peau='rose', epaules=1.16, ventre=.85, largeur=1.08, machoire=1.12, nez=1.45, age=1., cheveux=lin('#a9a8a4'), sourcils=1.6, haut=lin('#d9cba8'), bas=lin('#5b4a3a'), jambebois='D', yeux=lin('#5a8fae'), manches=1.); P.corps(); P.main('G'); P.main('D'); P.visage(); P.cheveu('milong'); P.barbe(.26, 1.25, moustache=1.5); gilet(P, lin('#6e2b2a'), ouvert=.075, long=.42, col2=lin('#c79a48'), manches=True); ceinture(P); tricorne(P, lin('#33261f'), plume=lin('#b7412f')); jambe_bois(P, 'D'); boutons(P, (1.12, 1.2, 1.28, 1.36)); boucle(P, 1); return P
def lila():
    P = Perso('lila', peau='brun', epaules=.88, femme=1., largeur=.96, machoire=.86, nez=.92, cheveux=lin('#2e1c17'), sourcils=.8, haut=lin('#efe6d2'), bas=lin('#3f6c86'), bottes=lin('#7a4a2c'), manches=.35, yeux=lin('#6a4a22'), taille=.96, hautbottes=.26); P.corps(); rayures(P, P.haut, lin('#35618c')); P.main('G', .4); P.main('D', .4); P.visage(); P.cheveu('tresse'); bandana(P, lin('#d9862e'), lin('#f6e3b4')); ceinture(P, foulard=lin('#c74b36')); boucle(P, 1); boucle(P, -1); return P
def anselme():
    P = Perso('anselme', peau='clair', epaules=.94, largeur=.93, machoire=.88, nez=1.25, nezlong=1., age=1., cheveux=lin('#e4e0d8'), sourcils=1.4, haut=lin('#e9e2cf'), bas=lin('#6a5f4e'), bottes=lin('#3a2a20'), manches=.55, yeux=lin('#5f8f6a'), taille=1.04, hautbottes=.16); P.corps(); P.main('G'); P.main('D'); P.visage(); P.cheveu('savant'); P.barbe(0, moustache=1.15); gilet(P, lin('#3f6a5c'), ouvert=.045, col2=lin('#5b8a78')); ceinture(P); lunettes(P); lunettes_atelier(P, .112); boutons(P, (1.02, 1.09, 1.16, 1.23)); T = Maille(); [boule(T, (.030, .018, .012), (s * .030, 1.462, .072), lin('#b7412f'), 8, 6, R=rz(s * .2)) for s in (-1, 1)]; boule(T, .012, (0, 1.462, .078), lin('#8f3024'), 7, 5); P.aj('tissu', T, 'poitrine'); return P
def passeur():
    P = Perso('passeur', peau='hale', epaules=1.06, ventre=.35, largeur=1.04, machoire=1.05, nez=1.35, age=1., cheveux=lin('#dedad0'), sourcils=1.5, haut=lin('#3d5470'), bas=lin('#4a4a4e'), manches=1., yeux=lin('#6f97a8')); P.corps(); P.main('G', .9); P.main('D', .9); P.visage(); P.cheveu('court'); P.barbe(.10, 1.05, moustache=1.2); gilet(P, lin('#c99a35'), ouvert=.05, long=.30, manches=True, col2=lin('#dcb14e')); casquette(P, lin('#2f4460')); return P
def mado():
    P = Perso('mado', peau='rose', epaules=1.04, femme=1., ventre=.45, largeur=1.05, machoire=1.0, nez=1.05, cheveux=lin('#b4502a'), sourcils=1., haut=lin('#5f8f82'), bas=lin('#5a3a35'), bottes=lin('#4a2e22'), manches=.12, yeux=lin('#4f8a5a'), hautbottes=.22); P.corps(); P.main('G'); P.main('D'); P.visage(); P.cheveu('chignon'); jupe(P, lin('#7a3b34'), .34, lin('#d9b25a')); tablier(P, lin('#e8dcc2')); return P
def firmin():
    P = Perso('firmin', peau='fonce', epaules=1.0, largeur=.98, machoire=.95, nez=1.12, cheveux=lin('#1f1714'), sourcils=1.1, haut=lin('#e6d3a0'), bas=lin('#7d3b3f'), bottes=lin('#3a251a'), manches=.45, yeux=lin('#4a2f1a'), crocs=1.6); P.corps(); P.main('G', .75); P.main('D', .6); P.visage(); P.cheveu('frise'); P.barbe(0, moustache=1.35); gilet(P, lin('#2f6d78'), ouvert=.05, col2=lin('#dca640')); feutre(P, lin('#5a3b2c'), lin('#dca640'), lin('#3f9c8a')); ceinture(P, foulard=lin('#dca640')); boucle(P, -1); return P
def nour():
    P = Perso('nour', peau='hale', epaules=.94, femme=1., largeur=1.0, machoire=.95, nez=1.05, age=.6, cheveux=lin('#6e6a66'), sourcils=1., haut=lin('#d8c9a6'), bas=lin('#5b6b4a'), bottes=lin('#6f7f3a'), manches=.4, yeux=lin('#5c4424'), hautbottes=.44, taille=.97); P.corps(); P.main('G', .9); P.main('D', .9); P.visage(); P.cheveu('milong'); chapeaupaille(P, lin('#d9b56a'), lin('#a63d30')); gilet(P, lin('#8a6b3c'), ouvert=.06, bas=.96, col2=lin('#6e5430')); echarpe(P, lin('#4b8f8a'), False); return P
def ulysse():
    P = Perso('ulysse', peau='clair', epaules=.92, largeur=.95, machoire=.9, nez=1.2, cheveux=lin('#c77a35'), sourcils=1.1, haut=lin('#c95a3c'), bas=lin('#38506b'), manches=1., yeux=lin('#4f8aa0'), taille=1.02); P.corps(); P.main('G'); P.main('D'); P.visage(); P.cheveu('court'); bonnet(P, lin('#3b7f8a'), lin('#e8d9a8')); lunettes_atelier(P, .070); echarpe(P, lin('#e3b341')); ceinture(P); return P
def balthazar():
    P = Perso('balthazar', peau='brun', epaules=1.22, ventre=.15, largeur=1.06, machoire=1.25, nez=1.3, age=.4, cheveux=lin('#241a18'), sourcils=1.4, haut=lin('#d6cdb8'), bas=lin('#3b3238'), manches=.2, yeux=lin('#6a4522'), cacheoeil=-1, taille=1.05, hautbottes=.42); P.corps(); P.main('G'); crochet(P, 'D'); P.visage(); P.cheveu('court'); P.barbe(.045, 1.1, moustache=1.); bandana(P, lin('#8f2f33')); gilet(P, lin('#4a3a2c'), ouvert=.08, col2=lin('#6e5640')); ceinture(P); cache(P, -1); boucle(P, 1); return P
TOUS = dict(barbe_grise=barbe_grise, lila=lila, anselme=anselme, passeur=passeur, mado=mado, firmin=firmin, nour=nour, ulysse=ulysse, balthazar=balthazar)
def fab(n): return TOUS[n]()
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp; l = sys.argv[1:] or list(TOUS)
    with ProcessPoolExecutor(4, mp_context=mp.get_context('fork')) as ex: ps = list(ex.map(fab, l))
    for P in ps:
        E = Export(); os_ = cote_os(P.epaules); r = E.repere(P.nom, extras=dict(taille=P.taille)); sk = E.squelette(os_, r); E.objet('corps', P.m, skin=sk); t = [i for i, n in enumerate(E.noeuds) if n['name'] == 'tete'][0]; T = dict((n, np.array(p, float)) for n, _, p in os_)['tete']; E.objet('paupieres', {'peau': P.pau}, P.axe_yeux - T, t); E.ecrire('p_' + P.nom)
