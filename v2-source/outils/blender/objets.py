"""Bras du joueur (main fermable, manche retroussée, montre) et objets tenus.
Bras : poignet à l'origine, doigts vers -z, paume vers -y, avant-bras vers +z ; gauche = pouce vers +x.
Objets : l'origine est au creux de la main, y = axe du manche, -z = devant."""
from charpente import *
PEAU = lin('#d59a72'); KAKI = lin('#8a7f4c'); CUIR = lin('#5e3c26'); CUIVRE = lin('#c77b4a')
DOIGTS = [('index', .0300, .000, .092, (.036, .026, .021), .0128), ('majeur', .0098, .002, .096, (.040, .029, .023), .0132), ('annulaire', -.0102, .001, .092, (.037, .027, .022), .0126), ('auriculaire', -.0290, -.002, .083, (.029, .020, .018), .0110)]

def os_main():
    O = [('avant', None, (0, 0, .26)), ('main', 'avant', (0, 0, 0))]
    for n, x, y, z, l, r in DOIGTS:
        zz = -z; d = [zz, zz - l[0], zz - l[0] - l[1]]; O += [(f'{n}{i}', 'main' if i == 0 else f'{n}{i - 1}', (x * (1 + .10 * i), y - .001 * i, d[i])) for i in range(3)]
    O += [('pouce0', 'main', (.026, -.006, -.020)), ('pouce1', 'pouce0', (.051, -.013, -.050)), ('pouce2', 'pouce1', (.063, -.016, -.080))]; return O
def bras(s):
    P = {n: np.array(p, float) for n, _, p in os_main()}; N_ = [n for n, _, _ in os_main()]; S = Sculpture(); p = PEAU; ros = np.clip(p * [1.10, .90, .86], 0, 1)
    S.cone((0, 0, .27), (0, -.001, .10), .049, .038, p, .02).cone((0, -.001, .10), (0, 0, .012), .0385, .0290, p, .02); S.pave((.0, .001, -.044), (.083, .031, .092), .0145, p, .016); S.oeuf((.024, -.010, -.034), (.020, .017, .034), ros, .012).oeuf((-.028, -.009, -.044), (.015, .015, .036), ros, .012)
    seg = [(P['avant'], P['main'] + [0, 0, .012], .035), (P['main'] + [0, 0, -.004], P['main'] + [0, 0, -.078], .034)]; noms = ['avant', 'main']
    for n, x, y, z, l, r in DOIGTS:
        a = [P[f'{n}{i}'] for i in range(3)]; b = a[2] + [x * .10, -.001, -l[2] + r * .7]; ch = a + [b]; rr = [r, r * .97, r * .90, r * .70]; S.cone(a[0] + [0, 0, .016], a[0], r * .92, r * 1.02, p, .012)
        for i in range(3): S.cone(ch[i], ch[i + 1], rr[i], rr[i + 1], p if i < 2 else ros, .0045); noms.append(f'{n}{i}'); seg.append((ch[i] - [0, 0, .003], ch[i + 1], r * .8))
        S.oeuf(a[0] + [0, r * .62, .002], (r * .72, r * .55, r * .80), ros, .006); S.oeuf(b + [0, r * .52, .001], (r * .52, r * .20, r * .62), np.clip(p * [1.12, 1.12, 1.16], 0, 1), .0012)
    a = [P[f'pouce{i}'] for i in range(3)] + [np.array([.066, -.017, -.104])]; rr = [.0200, .0158, .0140, .0105]
    for i in range(3): S.cone(a[i], a[i + 1], rr[i], rr[i + 1], p if i < 2 else ros, .010 if i == 0 else .005); noms.append(f'pouce{i}'); seg.append((a[i], a[i + 1], .013))
    S.oeuf(a[3] + [.004, .0085, .003], (.0062, .0030, .0085), np.clip(p * [1.12, 1.12, 1.16], 0, 1), .0012, ry(-.2) @ rz(-.35))
    M = S.mailler(.0030, 5200, lambda G: (fbm3(G * 60, 2) - .5) * .0008, 1, .06); t = M.tab(); v = t['p']; j, w = poids_os(v, seg, .010); T = Maille(); ordre = np.array([N_.index(n) for n in noms])[j]; mir = np.array([s, 1, 1.]); f = t['f'] if s > 0 else t['f'][:, ::-1]; T.ajouter(v * mir, f, t['n'] * mir, t['c'][:, :3], t['c'][:, 3], None, ordre, w)
    # manche retroussée en deux plis
    Q = Sculpture(); Q.cone((0, 0, .150), (0, -.002, .30), .0505, .063, KAKI, .004).cone((0, 0, .1345), (0, 0, .1580), .0630, .0650, KAKI * 1.16, .0015).cone((0, 0, .1080), (0, 0, .1290), .0665, .0690, KAKI * 1.32, .0015); Q.pave((0, 0, .060), (.2, .2, .088), .001, None, .002, ID, '-'); Q.cone((0, 0, .06), (0, 0, .118), .050, .050, None, .002, '-')
    pli = lambda G: .0022 * np.sin(np.arctan2(G[..., 1], G[..., 0]) * 5 + G[..., 2] * 60) * lisse(.13, .20, G[..., 2]) + (fbm3(G * 40, 2) - .5) * .0030; q = Q.mailler(.0034, 3000, pli, 0, .05).tab(); f = q['f'] if s > 0 else q['f'][:, ::-1]; L = Maille(); n = len(q['p']); L.ajouter(q['p'] * mir, f, q['n'] * mir, q['c'][:, :3], q['c'][:, 3], None, np.zeros((n, 4), int), np.tile([1., 0, 0, 0], (n, 1)))
    m = {'peau': T, 'tissu': L}
    if s > 0:   # montre
        W, B_ = Maille(), Maille(); z = .034; e = np.linspace(0, 2 * math.pi, 25); rr = [(.0365, .0335)]; P_, F, C = [], [], []
        for a in e: 
            for dz, k in ((-.0095, 1.), (-.0085, 1.07), (.0085, 1.07), (.0095, 1.)): P_.append((math.cos(a) * .0345 * k, math.sin(a) * .0315 * k, z + dz)); C.append(CUIR * (1.5 if abs(dz) < .009 else .9))
        for i in range(24):
            for k in range(3): q0 = i * 4 + k; F += [(q0, q0 + 1, q0 + 4), (q0 + 1, q0 + 5, q0 + 4)]
        P_ = np.array(P_); W.ajouter(P_, F, norm(P_ - [0, 0, z] * np.ones((len(P_), 1))), np.array(C)); 
        tour(B_, [(.018, .000), (.0215, .003), (.0215, .0085), (.0195, .0108), (.0172, .0108), (.0170, .0092)], LAITON, 28, (0, .0310, z)); tour(B_, [(.0032, 0), (.0036, .001), (.0036, .005), (0, .0055)], LAITON, 8, (0, .0365, z - .0215), rx(-math.pi / 2)); [boite(B_, (.008, .004, .013), (q * .0225, .0310, z), rz(-q * .5), LAITON, b=.001) for q in (-1, 1)]
        for k, X in (('tissu', W), ('metal', B_)): t = X.tab(); n = len(t['p']); m.setdefault(k, Maille()).ajouter(t['p'], t['f'], t['n'], t['c'][:, :3], 1., None, np.zeros((n, 4), int), np.tile([1., 0, 0, 0], (n, 1)))
    return m

def pelle():
    B = Bati(); M = B['bois']; poutre(M, (0, -.78, 0), (0, .10, 0), .034, .032, lin('#a87c4e'), ref=(0, 0, 1)); tube(M, [(-.055, .165, 0), (-.030, .105, 0), (0, .085, 0), (.030, .105, 0), (.055, .165, 0)], .014, lin('#8a5f3a'), 8); tube(M, [(-.062, .168, 0), (.062, .168, 0)], .0165, lin('#a87c4e'), 9); m = B['metal']; tour(m, [(.019, -.60), (.021, -.595), (.024, -.74), (.021, -.80)][::-1], FER * 1.6, 10)
    P, F, C = [], [], []; nx, ny = 9, 11
    for f in (0, 1):
        for i in range(nx):
            for j in range(ny):
                u, v = i / (nx - 1) * 2 - 1, j / (ny - 1); w = .105 * (1 - .10 * v) * math.sqrt(max(0, 1 - max(0, (v - .55) / .45) ** 2.2)); w = max(w, .002); x = u * w; y = -.755 - .30 * v; z = .028 * u * u - .012 + .03 * v * v - .02 * math.exp(-((u / .25) ** 2)) * (1 - v) + (.003 if f else -.003); P.append((x, y, z)); C.append(FER * (1.7 + .9 * lisse(.72, 1., v) + .5 * (abs(u) > .8)) * (.85 + .3 * bruit3(np.array([x * 30, y * 20, f]))))
    for f in (0, 1):
        for i in range(nx - 1):
            for j in range(ny - 1): a = f * nx * ny + i * ny + j; q = [(a, a + 1, a + ny), (a + 1, a + ny + 1, a + ny)]; F += q if not f else [g[::-1] for g in q]
    P = np.array(P); n = normales(P, np.array(F)); m.ajouter(P, F, n, np.array(C)); B.rep['prise2'] = (0, -.36, 0); return B
def boussole():
    B = Bati(); m = B['metal']; tour(m, [(0, -.012), (.034, -.012), (.041, -.006), (.042, .006), (.0385, .010), (.0365, .010), (.036, .004), (0, .004)], [LAITON * .8, LAITON, LAITON, LAITON * 1.15, LAITON * 1.2, LAITON * .9, lin('#efe3c4') * .8, lin('#efe3c4')], 32); R = rx(-1.95); tour(m, [(0, 0), (.036, 0), (.041, .003), (.0415, .008), (.038, .009), (.034, .005), (0, .004)], LAITON, 32, np.array([0, .010, -.042]) + R @ np.array([0, 0, -.042]), R); tube(m, [(-.008, .010, -.043), (.008, .010, -.043)], .003, LAITON, 7)
    for k in range(32): a = k * math.pi / 16; l = .009 if k % 8 == 0 else .005 if k % 4 == 0 else .003; boite(B['uni'], (.0009 if k % 4 else .0016, .0006, l), (math.sin(a) * (.0335 - l / 2), .0044, -math.cos(a) * (.0335 - l / 2)), ry(-a), lin('#a63d30') if k == 0 else lin('#2c2620'), b=.0001)
    for k in range(4):
        for q in (-1, 1): a = k * math.pi / 2; d = np.array([math.sin(a), 0, -math.cos(a)]); e = np.array([d[2], 0, -d[0]]) * q; V = np.array([[0, .0043, 0], d * .021 + [0, .0043, 0], (d + e) * .0045 + [0, .0043, 0]]); B['uni'].ajouter(V, [(0, 1, 2), (0, 2, 1)], np.tile([0, 1., 0], (3, 1)), lin('#3f6f8f') if q > 0 else lin('#9db7bd'))
    tour(B['verre'], [(.0365, .0092), (0, .0098)], lin('#dff2f4'), 24); return B
def aiguille():
    B = Bati(); V = np.array([[-.0042, .0068, 0], [0, .0068, -.029], [.0042, .0068, 0], [0, .0078, 0], [0, .0068, .029]]); n = np.tile([0, 1., 0], (3, 1)); [B['metal'].ajouter(V[list(t)], [(0, 1, 2), (0, 2, 1)], n, c) for t, c in (((0, 1, 3), lin('#c63c2c')), ((1, 2, 3), lin('#a52f22')), ((0, 3, 4), lin('#e8e2d4')), ((3, 2, 4), lin('#c9c2b2')))]; tour(B['metal'], [(.003, .006), (.0028, .0085), (0, .009)], LAITON, 10); return B
def lunette(k):
    B = Bati(); m = B['metal']; R = rx(-math.pi / 2); L = LAITON
    if k == 0: tour(m, [(.0, .055), (.017, .055), (.021, .052), (.021, .040), (.0205, .035), (.0205, -.10), (.0225, -.102), (.0225, -.115), (.019, -.116)][::-1], [L] * 9, 20, R=R); tour(B['uni'], [(.0214, -.095), (.0222, -.092), (.0222, .025), (.0214, .028)], CUIR * 1.2, 20, R=R); tour(B['uni'], [(.014, .0552), (0, .0553)], lin('#0b0f14'), 16, R=R @ rz(0))
    if k == 1: tour(m, [(.0235, -.10), (.0245, -.098), (.0245, .055), (.0265, .058), (.0265, .072), (.023, .074)], L, 20, R=R); [tour(m, [(.0246, y), (.0255, y + .002), (.0246, y + .004)], L * .7, 20, R=R) for y in (-.05, .02)]
    if k == 2: tour(m, [(.0275, -.08), (.0285, -.078), (.0285, .085), (.0335, .092), (.0335, .115), (.030, .117), (.029, .100)], L, 22, R=R); tour(B['vitre'], [(.029, .104), (0, .110)], lin('#26455a'), 20, R=R)
    return B
def lampetempete():
    """lanterne à main : anse en haut, à l'origine"""
    B = Bati(); m = B['metal']; tube(m, [(.062 * math.cos(a), -.085 + .085 * math.sin(a), 0) for a in np.linspace(-.15, math.pi + .15, 17)], .0036, FER * 1.7, 7); tube(B['bois'], [(-.030, .0015, 0), (.030, .0015, 0)], .0095, lin('#8a5f3a'), 9)
    tour(m, [(.0, -.105), (.018, -.107), (.022, -.118), (.040, -.128), (.054, -.146), (.056, -.152), (.045, -.153)][::-1], LAITON, 18); tour(m, [(0, -.306), (.058, -.306), (.063, -.300), (.063, -.286), (.052, -.276), (.045, -.272), (.044, -.270), (0, -.270)], LAITON, 18); [tube(m, [(math.cos(a) * .052, -.148, math.sin(a) * .052), (math.cos(a) * .0555, -.21, math.sin(a) * .0555), (math.cos(a) * .052, -.280, math.sin(a) * .052)], .0028, FER * 1.7, 6) for a in np.arange(4) * math.pi / 2 + .78]; tour(m, [(.0565, -.213), (.0580, -.210), (.0565, -.207)], FER * 1.7, 18)
    tour(B['verre'], [(.044, -.270), (.050, -.245), (.050, -.185), (.043, -.152)], lin('#ffe9c0'), 16); tour(m, [(.010, -.272), (.010, -.255), (.004, -.252), (0, -.252)], FER * 1.5, 8); return B
def flamme(): B = Bati(); tour(B['braise'], [(0, -.256), (.0085, -.246), (.0115, -.236), (.0085, -.219), (.0035, -.203), (0, -.194)], [lin('#ff8a2a'), lin('#ffb347'), lin('#ffdf8a'), lin('#ffd071'), lin('#ffb040'), lin('#ff9a30')], 9); return B
def canne(k):
    B = Bati(); M = B['bois']; c = [lin('#a9773f'), lin('#8a5c30')]
    if k == 0: tour(M, [(0, -.19), (.016, -.19), (.0185, -.18), (.0165, -.165), (.0155, -.06), (.018, .0), (.0155, .08), (.0145, .10), (.0118, .105)], [CUIR, CUIR, CUIR, CORDE, CORDE, CORDE, CORDE, CUIR, CUIR], 12); tour(M, [(.0118, .10), (.0100, .38)], c[0], 9); m = B['metal']; tube(m, [(0, -.115, -.014), (0, -.115, -.040)], .005, LAITON, 7); tour(m, [(.0, -.018), (.031, -.018), (.031, -.014), (.012, -.012), (.012, .012), (.031, .014), (.031, .018), (0, .018)], LAITON, 18, (0, -.115, -.064), rz(math.pi / 2)); tour(B['uni'], [(.022, -.0125), (.024, 0), (.022, .0125)], lin('#e9e1c8'), 14, (0, -.115, -.064), rz(math.pi / 2))
    else: r0, r1 = .0100 - .0017 * (k - 1), .0100 - .0017 * k; L = .30; tour(M, [(r0, 0), (r1, L)], c[k % 2], 8); m = B['metal']; tour(m, [(r0 + .0015, -.006), (r0 + .002, 0), (r0 + .0015, .012)], LAITON, 8); tube(m, [(.007 * math.cos(a), L * .92, -.010 - r1 + .007 * math.sin(a)) for a in np.linspace(0, 6.28, 9)], .0011, LAITON, 5)
    return B
def manivelle(): B = Bati(); tube(B['metal'], [(.019, 0, 0), (.030, 0, 0), (.031, .030, 0)], .003, LAITON, 6); tube(B['bois'], [(.030, .030, 0), (.052, .030, 0)], .0062, lin('#6d3a2c'), 8); return B
def bouchon(): B = Bati(); tour(B['peint'], [(0, -.075), (.004, -.07), (.012, -.045), (.040, -.018), (.046, .0), (.040, .020), (.014, .042), (.006, .055), (.005, .115), (.0, .118)], [ROUGE[0], CREME[1], CREME[1], CREME[1], CREME[1], ROUGE[1], ROUGE[1], ROUGE[1], CREME[1], CREME[1]], 14); return B
def batte():
    B = Bati(); tour(B['bois'], [(0, -.13), (.022, -.13), (.026, -.12), (.022, -.105), (.0165, -.095), (.0165, .12), (.020, .20), (.030, .36), (.037, .50), (.038, .62), (.030, .68), (0, .69)], [lin('#8a5a34')] * 4 + [CORDE] * 2 + [lin('#b98a55')] * 6, 14); [tour(B['peint'], [(r, y), (r + .0015, y + .004), (r + .0015, y + e), (r, y + e + .004)], c, 14) for r, y, e, c in ((.0365, .50, .03, ROUGE[1]), (.0378, .555, .012, JAUNE[0]))]; return B
def casque():
    """casque de scaphandrier ; centre de la tête à l'origine, hublot vers -z"""
    B = Bati(); m = B['metal']; c = CUIVRE; th = np.linspace(.12, math.pi - .62, 16); n = 40; P, F, N_, C = [], [], [], []
    for sgn, r in ((1, .235), (-1, .222)):
        k0 = len(P)
        for a in th:
            for i in range(n): b = i / n * 2 * math.pi; d = np.array([math.sin(a) * math.sin(b), math.cos(a) * 1.06, math.sin(a) * math.cos(b)]); P.append(d * r); N_.append(d * sgn); C.append(c * (.85 + .3 * bruit3(d * 6)) if sgn > 0 else c * .28)
        for i in range(len(th) - 1):
            for j in range(n):
                a_, b_ = k0 + i * n + j, k0 + i * n + (j + 1) % n; ctr = np.mean([P[q] for q in (a_, b_, a_ + n, b_ + n)], 0)
                if ctr[2] < -.10 and math.hypot(ctr[0], ctr[1]) < .118: continue
                F += [(a_, a_ + n, b_), (b_, a_ + n, b_ + n)] if sgn > 0 else [(a_, b_, a_ + n), (b_, b_ + n, a_ + n)]
    m.ajouter(P, F, norm(np.array(N_)), np.array(C)); R = rx(-math.pi / 2); tour(m, [(.112, .165), (.140, .165), (.146, .180), (.146, .222), (.136, .236), (.116, .236), (.110, .222), (.110, .165)], LAITON, 32, R=R); [boule(m, .0085, R @ np.array([.130 * math.cos(a), .237, .130 * math.sin(a)]), LAITON * 1.2, 7, 5) for a in np.arange(12) * math.pi / 6]
    for s_ in (-1, 1): Rs = rz(-s_ * math.pi / 2); tour(m, [(.052, .205), (.070, .205), (.072, .245), (.060, .252), (.050, .245)], LAITON, 20, (0, .02, 0), Rs); tour(B['vitre'], [(.052, .235), (0, .240)], lin('#26455a'), 16, (0, .02, 0), Rs)
    tour(m, [(.176, -.175), (.215, -.175), (.215, -.205), (.255, -.225), (.262, -.245), (.200, -.248), (.180, -.215)], c, 32); tour(m, [(0, .246), (.03, .243), (.034, .262), (.016, .285), (0, .287)], LAITON, 14); tour(m, [(.020, .215), (.026, .235), (.022, .28), (.030, .285), (.030, .305), (.018, .306)], LAITON, 12, (0, .06, 0), rx(math.pi * .60)); return B
def banjo():
    """banjo : centre de la caisse à l'origine, manche vers +y, peau vers +z"""
    B = Bati(); R = rx(math.pi / 2); tour(B['metal'], [(.128, -.040), (.146, -.040), (.149, .030), (.142, .036), (.134, .036)], LAITON, 28, R=R); tour(B['bois'], [(0, -.050), (.120, -.048), (.138, -.036), (.138, .02)], lin('#7a4a2c'), 28, R=R); tour(B['peint'], [(.137, .034), (0, .035)], lin('#efe6cf'), 28, R=R)
    for k in range(16): a = k * math.pi / 8; boite(B['metal'], (.010, .010, .045), (math.cos(a) * .152, math.sin(a) * .152, .005), rz(a), LAITON * .9, b=.002)
    M = B['bois']; poutre(M, (0, .10, .020), (0, .62, .020), .044, .030, lin('#6e4128'), ref=(0, 0, 1), fuseau=.85); boite(M, (.050, .52, .008), (0, .36, .040), ID, lin('#2c1c16'), b=.002); boite(M, (.068, .13, .018), (0, .680, .018), rx(-.12), lin('#6e4128'), b=.010); [boite(B['metal'], (.044, .0022, .003), (0, .12 + .48 * (1 - .84 ** k) / .75 * .80, .0455), ID, LAITON * 1.2, b=.0004) for k in range(1, 12)]
    for k in range(4): x = (k - 1.5) * .0095; tube(B['metal'], [(x * 1.2, -.075, .050), (x, .625, .046)], .0008, lin('#f4efdc'), 4); [tube(B['metal'], [(q * .030, .655 + .04 * (k // 2), .018), (q * .058, .655 + .04 * (k // 2), .018)], .005, CREME[1], 6) for q in ((-1,) if k % 2 else (1,))]
    boite(B['bois'], (.060, .012, .014), (0, -.075, .042), ID, lin('#c49a62'), b=.002); return B
def corbeille(): return None

if __name__ == '__main__':
    liste = dict(pelle=(pelle, .3), boussole=(boussole, .05), aiguille=(aiguille, .02), lunette0=(lambda: lunette(0), .1), lunette1=(lambda: lunette(1), .1), lunette2=(lambda: lunette(2), .1), lanterne=(lampetempete, .1), flamme=(flamme, .01), **{f'canne{k}': ((lambda k: lambda: canne(k))(k), .1) for k in range(7)}, manivelle=(manivelle, .05), bouchon=(bouchon, .05), batte=(batte, .2), casque=(casque, .2), banjo=(banjo, .2))
    E = Export()
    for n, (f, p) in liste.items():
        b = f()
        if n not in ('flamme', 'aiguille', 'casque'): b.ombrer(p, .7, 12, False)
        b.exporter(E, n)
    for s, n in ((1, 'brasG'), (-1, 'brasD')):
        r = E.repere(n); o = [(a, p, (q[0] * s, q[1], q[2])) for a, p, q in os_main()]; sk = E.squelette(o, r, n + '_'); E.objet(n + '_maille', bras(s), skin=sk)
    E.ecrire('objets')
