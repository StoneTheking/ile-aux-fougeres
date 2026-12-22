"""Fabrique l'île hors ligne : relief, érosion, lac, rivière, chemins, biomes, placement de la nature.

Repère : x vers l'est, z vers le sud, y vers le haut. 1 unité = 1 m, mer à 0.
Sorties dans public/monde/. Usage : python outils/ile.py [--apercu fichier.png]
"""
import sys, json, os, gzip
import numpy as np
from numba import njit, prange
from scipy import ndimage as ndi
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(ICI, '..', 'public', 'monde')
N, TAILLE = 1025, 1200.0
C = TAILLE / (N - 1)
axe = -TAILLE / 2 + np.arange(N) * C
X, Z = np.meshgrid(axe, axe)  # H[j,i] : j suit z, i suit x

# ------------------------------------------------------------------ bruit
@njit(cache=True)
def _h(ix, iz, s):
    h = (ix * 374761393 + iz * 668265263 + s * 1442695040888963407) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFFFFFF) / 4294967295.0

@njit(cache=True, parallel=True)
def bruit(x, z, s):
    out = np.empty(x.shape)
    xf, zf, of = x.ravel(), z.ravel(), out.ravel()
    for k in prange(xf.size):
        ix, iz = int(np.floor(xf[k])), int(np.floor(zf[k]))
        fx, fz = xf[k] - ix, zf[k] - iz
        u = fx * fx * fx * (fx * (fx * 6 - 15) + 10); v = fz * fz * fz * (fz * (fz * 6 - 15) + 10)
        a, b, c, d = _h(ix, iz, s), _h(ix + 1, iz, s), _h(ix, iz + 1, s), _h(ix + 1, iz + 1, s)
        of[k] = (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v
    return out

def fbm(x, z, s, o=4, g=0.5):
    x, z = np.asarray(x, float), np.asarray(z, float)
    t, a, n = np.zeros(x.shape), 1.0, 0.0
    for i in range(o):
        t += a * bruit(x + 13.7 * i, z - 7.3 * i, s + i); n += a; a *= g; x = x * 2.03; z = z * 2.03
    return t / n

def lisse(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def melange(a, b, t): return a + (b - a) * t

def par_angle(points, ang):
    a = np.array([p[0] for p in points] + [points[0][0] + 360.0]); v = np.array([p[1] for p in points] + [points[0][1]])
    return CubicSpline(a, v, bc_type='periodic')(np.mod(ang - a[0], 360) + a[0])

# ------------------------------------------------------------------ lieux
LIEUX = dict(
    village=(118, 222), quai=(140, 303), taverne=(96, 204), phare=(300, -330), maisonPhare=(278, -312),
    falaise=(-372, -104), arrivee=(-186, 322), lac=(128, 6), cascade=(80, -40), lagune=(322, 196),
    cercle=(-222, 78), sommet=(-30, -75), cerisaie=(168, -168), verger=(262, 128), epave=(-70, -452), bambous=(-60, 175),
)
ALT_VILLAGE, ALT_LAC, ALT_PHARE, ALT_FALAISE = 11.0, 25.0, 26.0, 33.0

COTE = [(0, 392), (18, 400), (32, 408), (46, 392), (58, 338), (68, 312), (80, 330), (96, 380), (112, 392), (126, 378), (142, 388),
        (160, 372), (178, 398), (195, 412), (212, 404), (232, 372), (250, 384), (264, 338), (276, 344), (292, 384), (304, 440), (312, 478), (320, 448), (332, 384), (346, 372)]
FALAISE = [(0, .35), (14, 0), (45, 0), (75, 0), (115, 0), (148, 0), (162, .45), (176, 1), (214, 1), (234, .8), (254, .15), (266, 0), (276, 0), (290, .6), (304, 1), (322, 1), (338, .85), (350, .6)]

def creer_relief():
    ang = np.degrees(np.arctan2(Z, X))
    wx = X + (fbm(X * .011, Z * .011, 11, 4) - .5) * 74; wz = Z + (fbm(X * .011 + 40, Z * .011, 23, 4) - .5) * 74
    R = par_angle(COTE, np.degrees(np.arctan2(wz, wx)))
    champ = R - np.hypot(wx, wz)
    ilots = [(432, 318, 26, 4.0), (404, 352, 13, 2.2), (-448, 306, 22, 3.4), (-505, -262, 17, 17), (-478, -292, 9, 9), (-462, 10, 9, 21), (-484, 34, 6, 13), (-60, -500, 11, 5), (470, -170, 12, 12)]
    terre = champ > 0
    d = (ndi.distance_transform_edt(terre) - ndi.distance_transform_edt(~terre)) * C
    d = ndi.gaussian_filter(d, 2.2)
    cf = np.clip(par_angle(FALAISE, ang) + (fbm(X * .013, Z * .013, 31, 3) - .5) * .5, 0, 1)
    cf = lisse(.22, .72, cf)
    # fond marin : plage douce au sud, plus abrupt sous les falaises
    s = np.maximum(-d, 0)
    fond_doux = -(0.050 * s + 0.00042 * s * s)
    fond_raide = -(5.5 * lisse(0, 9, s) + 0.10 * s)
    mer = np.maximum(melange(fond_doux, fond_raide, cf), -44) + (fbm(X * .03, Z * .03, 41, 4) - .5) * 5 * lisse(20, 90, s)
    # terres
    collines = (fbm(X * .0085, Z * .0085, 51, 5) - .38) * 26
    plage = np.where(d < 38, d * .06, 2.28 + (d - 38) * .05) + (fbm(X * .05, Z * .05, 57, 3) - .5) * .8 * lisse(6, 20, d)
    base = plage + collines * lisse(34, 150, d) + 3.5 * lisse(60, 170, d)
    base = np.maximum(base, np.minimum(d * .06, 2.4))
    hf = 17 + 19 * fbm(X * .009 + 8, Z * .009, 61, 3)
    base = base + cf * hf * lisse(-.5, 9, d) * (1 - .6 * lisse(70, 210, d))
    # montagne : pic asymétrique, épaule, arêtes
    mwx = X + (fbm(X * .012, Z * .012, 71, 4) - .5) * 60; mwz = Z + (fbm(X * .012, Z * .012 + 30, 73, 4) - .5) * 60
    def bosse(cx, cz, r, e=1.0, a=0.0):
        dx, dz = mwx - cx, mwz - cz; ca, sa = np.cos(a), np.sin(a)
        q = np.hypot((dx * ca + dz * sa), (-dx * sa + dz * ca) * e) / r
        return np.interp(q, [0, .1, .25, .45, .7, 1.0, 1.3], [1, .86, .62, .36, .14, .03, 0])
    arete = 1 - np.abs(fbm(mwx * .011, mwz * .011, 81, 5) * 2 - 1); arete2 = 1 - np.abs(fbm(mwx * .034, mwz * .034, 83, 4) * 2 - 1)
    m = bosse(-30, -75, 232, 1.12, .5); m2 = bosse(-104, -146, 150, 1.0); m3 = bosse(-190, -60, 160, 1.5, .4)
    mont = m * 116 + m2 * 48 + m3 * 28
    mont += np.sqrt(np.clip(m + .5 * m2, 0, 1)) * ((arete - .55) * 46 + (arete2 - .55) * 17) * lisse(.03, .35, m + m2)
    h = np.where(d > 0, base + mont * lisse(10, 90, d), mer)
    # strates : gradins doux sur les pentes de roche
    pas = 11.0; q = h / pas; f = q - np.floor(q); st = (np.floor(q) + lisse(.35, .92, f)) * pas
    h = np.where(d > 25, melange(h, st, .42 * lisse(24, 60, h)), h)
    for (cx, cz, r, ht) in ilots:
        dd = np.hypot(X - cx, Z - cz) * (1 + .5 * (fbm(X * .06, Z * .06, 91, 3) - .5))
        if ht < 6: dome = np.where(dd < r, ht * (1 - (dd / r) ** 2), -(dd - r) * .10)
        else: dome = np.where(dd < r * 1.3, -6 + (ht + 6) * lisse(r * 1.25, r * .55, dd + (fbm(X * .15, Z * .15, 93, 3) - .5) * r), -(dd - r) * .35 - 6)
        h = np.maximum(h, dome)
    return h, d, cf

@njit(cache=True)
def eroder(m, masque, gouttes, graine):
    np.random.seed(graine); n = m.shape[0]
    for _ in range(gouttes):
        x, y = np.random.random() * (n - 3) + 1, np.random.random() * (n - 3) + 1
        if masque[int(y), int(x)] < .05: continue
        dx = dy = 0.0; v = 1.0; eau = 1.0; sed = 0.0
        for _p in range(64):
            i, j = int(x), int(y); u, w = x - i, y - j
            a, b, c, e = m[j, i], m[j, i + 1], m[j + 1, i], m[j + 1, i + 1]
            gx = (b - a) * (1 - w) + (e - c) * w; gy = (c - a) * (1 - u) + (e - b) * u
            h0 = a * (1 - u) * (1 - w) + b * u * (1 - w) + c * (1 - u) * w + e * u * w
            dx = dx * .08 - gx * .92; dy = dy * .08 - gy * .92
            l = np.hypot(dx, dy)
            if l < 1e-6: break
            dx /= l; dy /= l; x += dx; y += dy
            if x < 1 or y < 1 or x > n - 3 or y > n - 3: break
            i2, j2 = int(x), int(y); u2, w2 = x - i2, y - j2
            h1 = m[j2, i2] * (1 - u2) * (1 - w2) + m[j2, i2 + 1] * u2 * (1 - w2) + m[j2 + 1, i2] * (1 - u2) * w2 + m[j2 + 1, i2 + 1] * u2 * w2
            dh = h1 - h0; cap = max(-dh, .008) * v * eau * 4.5; mk = masque[j, i]
            if sed > cap or dh > 0:
                dep = min(dh, sed) if dh > 0 else (sed - cap) * .3
                sed -= dep; dep *= mk
                m[j, i] += dep * (1 - u) * (1 - w); m[j, i + 1] += dep * u * (1 - w); m[j + 1, i] += dep * (1 - u) * w; m[j + 1, i + 1] += dep * u * w
            else:
                er = min((cap - sed) * .28, -dh) * mk; sed += er
                for jj in range(max(j - 1, 0), min(j + 3, n)):
                    for ii in range(max(i - 1, 0), min(i + 3, n)):
                        r = 2.2 - np.hypot(ii - x + dx, jj - y + dy)
                        if r > 0: m[jj, ii] -= er * r * .105
            v = np.sqrt(max(0.0, v * v - dh * 3.5)); eau *= .975

def bilin(H, x, z):
    r = ndi.map_coordinates(H, [(np.atleast_1d(z) + TAILLE / 2) / C, (np.atleast_1d(x) + TAILLE / 2) / C], order=1, mode='nearest')
    return r if np.ndim(x) else r[0]

def courbe(pts, pas=1.0):
    p = np.array(pts, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    cs = CubicSpline(t, p) if len(p) > 2 else (lambda q: np.c_[np.interp(q, t, p[:, 0]), np.interp(q, t, p[:, 1])])
    return cs(np.linspace(0, t[-1], max(int(t[-1] / pas), 2)))

def aplanir(h, c, alt, r0, r1, pente=None):
    dd = np.hypot(X - c[0], Z - c[1]) * (1 + .22 * (fbm(X * .03, Z * .03, 101, 2) - .5))
    cible = alt if pente is None else alt + pente[0] * (X - c[0]) + pente[1] * (Z - c[1])
    return melange(h, cible, lisse(r1, r0, dd))

def tracer(H, a, b, interdit, cout_pente=9.0):
    """plus court chemin qui évite les pentes : donne des lacets naturels"""
    k = 4; h = ndi.zoom(H, 1 / k, order=1)[:257, :257]; n = h.shape[0]; c = TAILLE / (n - 1)
    bl = ndi.zoom(interdit.astype(float), 1 / k, order=1)[:n, :n] > .3
    J, I = np.mgrid[0:n, 0:n]; idx = J * n + I; L = []
    for dj, di in [(0, 1), (1, 0), (1, 1), (1, -1), (1, 2), (2, 1), (1, -2), (2, -1), (1, 3), (3, 1), (1, -3), (3, -1)]:
        j0, j1 = 0, n - dj; i0, i1 = max(0, -di), n - max(0, di)
        A = idx[j0:j1, i0:i1].ravel(); B = (idx[j0:j1, i0:i1] + dj * n + di).ravel()
        l = np.hypot(dj, di) * c; dh = np.abs(h.ravel()[A] - h.ravel()[B]) / l
        w = l * (1 + cout_pente * dh + 60 * np.maximum(dh - .28, 0) + 700 * np.maximum(dh - .5, 0))
        w = np.where(bl.ravel()[A] | bl.ravel()[B], w * 60, w); w = np.where((h.ravel()[A] < 1.0) | (h.ravel()[B] < 1.0), w * 30, w)
        L += [(A, B, w), (B, A, w)]
    M = coo_matrix((np.concatenate([l[2] for l in L]), (np.concatenate([l[0] for l in L]), np.concatenate([l[1] for l in L]))), shape=(n * n, n * n)).tocsr()
    f = lambda p: int(round((p[1] + TAILLE / 2) / c)) * n + int(round((p[0] + TAILLE / 2) / c))
    _, pr = dijkstra(M, indices=f(a), return_predecessors=True); q = f(b); ch = []
    while q >= 0 and q != f(a): ch.append(q); q = pr[q]
    ch.append(f(a)); ch = np.array(ch[::-1]); p = np.c_[-TAILLE / 2 + (ch % n) * c, -TAILLE / 2 + (ch // n) * c].astype(float)
    p[0] = a; p[-1] = b
    t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.linspace(0, t[-1], max(int(t[-1]), 4))
    p = np.c_[np.interp(q, t, p[:, 0]), np.interp(q, t, p[:, 1])]
    g = ndi.gaussian_filter1d(p, 4, axis=0, mode='nearest'); g[0] = a; g[-1] = b
    return g

def main():
    h, d, cf = creer_relief()
    print('relief', h.min(), h.max())
    # érosion, en protégeant côte et lieux habités
    masque = lisse(1.5, 9, h) * lisse(12, 45, d)
    for c, r in [('village', 80), ('phare', 40), ('falaise', 40), ('lac', 40)]: masque *= lisse(r * .6, r * 1.3, np.hypot(X - LIEUX[c][0], Z - LIEUX[c][1]))
    m = h / C; eroder(m, masque, 250000, 7); h2 = m * C
    h = melange(h2, ndi.gaussian_filter(h2, 1.3), .7)
    # sommet praticable
    ij = np.unravel_index(np.argmax(np.where(np.hypot(X + 30, Z + 75) < 70, h, -99)), h.shape); LIEUX['sommet'] = (float(X[ij]), float(Z[ij]))
    alt_s = float(h[ij]) - 4.5; h = aplanir(h, LIEUX['sommet'], alt_s, 5, 13)
    # lieux aplanis
    h = aplanir(h, LIEUX['village'], ALT_VILLAGE, 46, 84, (.0, -.018))
    h = aplanir(h, LIEUX['phare'], ALT_PHARE, 24, 44); h = aplanir(h, LIEUX['falaise'], ALT_FALAISE, 15, 30)
    h = aplanir(h, LIEUX['cercle'], float(bilin(h, *LIEUX['cercle'])), 15, 32)
    # la falaise de la tortue tombe droit dans la mer
    # lac
    lx, lz = LIEUX['lac']; a = np.arctan2(Z - lz, X - lx)
    rl = 52 + 9 * np.cos(2 * a + .6) + 6 * np.sin(3 * a) + 12 * (fbm(X * .03, Z * .03, 111, 3) - .5); dl = np.hypot(X - lx, Z - lz) - rl
    h = melange(h, np.maximum(ALT_LAC + .5 + np.clip(dl, 0, 60) * .05, melange(ALT_LAC + .6, h, .35)), lisse(42, 8, dl))
    h = np.where(dl < 6, melange(np.minimum(h, ALT_LAC + .5 + dl * .07), h, lisse(0, 6, dl)), h)
    h = np.where(dl < 0, ALT_LAC - .1 - 6.5 * lisse(0, 26, -dl) - .06 * np.maximum(-dl, 0), h)
    # torrent de montagne et cascade
    cx, cz = LIEUX['cascade']; haut = ALT_LAC + 27.0
    pied = lisse(16, 9, np.hypot(X - (cx + 10), Z - (cz + 11))); h = melange(h, np.minimum(h, ALT_LAC - 2.2), pied)
    dirv = ((X - cx) * .67 + (Z - cz) * .74)  # >0 côté lac
    pres = lisse(24, 15, np.hypot(X - cx, Z - cz)); h = np.where(dirv < 0, melange(h, np.maximum(h, haut + .9 - dirv * .10), pres), melange(h, np.minimum(h, ALT_LAC + 1.2), pres * lisse(0, 1.5, dirv) * lisse(22, 12, np.hypot(X - cx - 6, Z - cz - 7))))
    torrent = courbe([(28, -66), (45, -62), (60, -52), (72, -47), (79.5, -41.0)], .8); et = np.interp(np.linspace(0, 1, len(torrent)), [0, .35, .7, 1], [haut + 9, haut + 3.2, haut + .5, haut])
    riviere = courbe([(168, 26), (188, 38), (214, 46), (244, 40), (276, 48), (306, 66), (340, 74), (372, 78), (408, 82), (430, 84)], .8)
    hr = ndi.gaussian_filter1d(bilin(ndi.gaussian_filter(h, 3), riviere[:, 0], riviere[:, 1]), 6); er = np.minimum.accumulate(np.minimum(hr - .9, ALT_LAC)); er[:14] = ALT_LAC
    q = er / 4.2; f = q - np.floor(q); er = np.where(er > 2, (np.floor(q) + lisse(.62, .95, f)) * 4.2 * .8 + er * .2, er); er = np.minimum.accumulate(np.maximum(ndi.gaussian_filter1d(np.minimum(er, ALT_LAC), 1.3), 0.0)); er[:14] = ALT_LAC
    def creuser(h, pts, eau, larg, prof, berge):
        t = cKDTree(pts); dd, k = t.query(np.c_[X.ravel(), Z.ravel()], distance_upper_bound=larg + berge + 1); ok = np.isfinite(dd); k = np.where(ok, k, 0)
        dd = np.where(ok, dd, 1e3).reshape(h.shape); e = eau[k].reshape(h.shape); dd = dd + (fbm(X * .12, Z * .12, 121, 2) - .5) * 1.6
        lit = e - prof * (1 - np.clip(dd / larg, 0, 1) ** 2)
        h = np.where(dd < larg, np.minimum(h, lit), h); bd = lisse(larg + berge, larg, dd) * (dd >= larg) * lisse(.2, 1.2, h)
        return melange(h, np.clip(h, e + .15 + (dd - larg) * .12, e + .6 + (dd - larg) * .75), bd), dd
    h, dr = creuser(h, riviere, er, 4.2, 1.3, 9); h, dt = creuser(h, torrent, et, 2.4, .9, 6)
    # lagune : eau calme peu profonde derrière un cordon de sable
    gx, gz = LIEUX['lagune']; dg = np.hypot((X - gx) * .8, Z - gz) - (40 + 14 * (fbm(X * .035, Z * .035, 131, 3) - .5)); h = melange(h, .35 + np.clip(dg, 0, 30) * .05, lisse(26, 4, dg)); h = np.where(dg < 0, -.52 * lisse(0, 16, -dg) - .02 + .28 * lisse(0, -5, -dg), h)
    # chemins
    eau_douce = (dl < 3) | (dr < 6) | (dt < 5) | (dg < 3)
    pont = riviere[int(len(riviere) * .36)]; tg = riviere[int(len(riviere) * .36) + 3] - riviere[int(len(riviere) * .36) - 3]; tg /= np.hypot(*tg); nr = np.array([-tg[1], tg[0]])
    if nr[1] < 0: nr = -nr
    pA, pB = pont + nr * 9.5, pont - nr * 9.5
    for p in (pA, pB): h = aplanir(h, p, float(er[int(len(riviere) * .36)] + 1.7), 2.5, 7)
    L = LIEUX; v = (118, 226); chemins = {}
    itin = dict(plage=[L['arrivee'], (-70, 258), (60, 236), v], port=[v, (134, 262), (140, 296)], lac=[v, (150, 150), tuple(pA)], phare=[tuple(pB), (236, -40), (200, -150), (276, -290)],
                falaise=[(-150, 280), (-222, 100), (-300, -20), (-362, -98)], verger=[(150, 150), (250, 128), (300, 160)], nord=[(-362, -98), (-250, -210), (-70, -270), (110, -250), (240, -262)],
                sommet=[tuple(pB), (150, -70), (60, -140), L['sommet']], cercle=[(-222, 100), L['cercle']])
    for nom, pts in itin.items():
        ch = np.concatenate([tracer(h, pts[i], pts[i + 1], eau_douce) for i in range(len(pts) - 1)]); ch = np.vstack([ch[:1], ch[1:][np.hypot(*np.diff(ch, axis=0).T) > .2]])
        ch = ndi.gaussian_filter1d(ch, 3, axis=0, mode='nearest'); chemins[nom] = ch
        hc = ndi.gaussian_filter1d(bilin(h, ch[:, 0], ch[:, 1]), 7, mode='nearest'); t = cKDTree(ch); dd, k = t.query(np.c_[X.ravel(), Z.ravel()], distance_upper_bound=9); ok = np.isfinite(dd); k = np.where(ok, k, 0)
        dd = np.where(ok, dd, 99).reshape(h.shape); cible = hc[k].reshape(h.shape); w = lisse(6.5, 1.7, dd) * np.where(eau_douce, 0, 1); h = melange(h, cible, w)
        pente = np.abs(np.gradient(bilin(h, ch[:, 0], ch[:, 1]))); print(f'chemin {nom}: {len(ch)} m, pente max {pente.max():.2f}, 95% {np.quantile(pente, .95):.2f}')
    for nom in ('sommet', 'nord', 'falaise', 'phare'):  # second passage : marche régulière au milieu du sentier, même dans les lacets serrés
        ch = chemins[nom]; hc = ndi.gaussian_filter1d(bilin(h, ch[:, 0], ch[:, 1]), 5, mode='nearest'); dd, k = cKDTree(ch).query(np.c_[X.ravel(), Z.ravel()], distance_upper_bound=5); ok = np.isfinite(dd); k = np.where(ok, k, 0); h = melange(h, hc[k].reshape(h.shape), lisse(3.6, 1.2, np.where(ok, dd, 99).reshape(h.shape)) * np.where(eau_douce, 0, 1))
    tous = np.vstack(list(chemins.values())); dch = cKDTree(tous).query(np.c_[X.ravel(), Z.ravel()], distance_upper_bound=60)[0].reshape(h.shape); dch = np.where(np.isfinite(dch), dch, 60)
    # accès du ponton : fond assez profond
    qx, qz = L['quai']; axeq = lisse(16, 7, np.abs(X - qx)) * lisse(qz + 8, qz + 40, Z) * lisse(qz + 120, qz + 70, Z); h = melange(h, np.minimum(h, -3.2), axeq)

    # ------------------------------------------------------------ champs dérivés
    terre = h > 0; terre = ndi.binary_opening(terre, iterations=1); lab, nb = ndi.label(~terre); mer_lab = lab[2, 2]; mer = lab == mer_lab
    dist = ndi.gaussian_filter((ndi.distance_transform_edt(~mer) - ndi.distance_transform_edt(mer)) * C, 1.5)
    gz_, gx_ = np.gradient(h, C); pente = np.hypot(gx_, gz_); gs = ndi.gaussian_filter(h, 14); ouvert = np.clip(.5 + (h - gs) * .035, 0, 1)
    eau_h = np.full(h.shape, 0.0); vd = np.hypot(X - v[0], Z - v[1]); n1 = fbm(X * .016, Z * .016, 201, 4); n2 = fbm(X * .03, Z * .03, 203, 3); n3 = fbm(X * .07, Z * .07, 205, 2)
    sable = lisse(3.0, 1.7, h + (n3 - .5) * 1.6) * lisse(.9, .5, pente) * (dl > 14) * (dr > 9)
    sable = np.maximum(sable, lisse(4.5, 1, np.abs(dl)) * .8 * lisse(.6, .3, n2)); sable = np.maximum(sable, lisse(12, 2, dg))
    use = lisse(2.3, .9, dch + (n3 - .5) * 1.3) * np.maximum(lisse(.75, .4, pente), .85 * lisse(2.1, 1.0, dch)); place = lisse(12.5, 7.5, np.hypot(X - 118, Z - 224) + (n3 - .5) * 5); use = np.maximum(use * (1 - .9 * sable), place)
    for b in json.load(open(os.path.join(ICI, 'village.json')))['batiments']: use = np.maximum(use, lisse(b['rayon'] * .95, b['rayon'] * .6, np.hypot(X - b['pos'][0], Z - b['pos'][1]) + (n3 - .5) * 1.5))
    for nom_, r_ in (('phare', 5.2), ('maisonPhare', 5.0)): use = np.maximum(use, lisse(r_, r_ * .8, np.hypot(X - L[nom_][0], Z - L[nom_][1])))
    ouest = lisse(40, -120, X + (n1 - .5) * 120); humide = np.clip(.25 + .55 * ouest + (n1 - .5) * .9 - .3 * lisse(35, 90, h) + .25 * lisse(50, 10, np.abs(dl)), 0, 1)

    # ------------------------------------------------------------ placement
    rng = np.random.default_rng(4242); G = {}; pris = []  # pris : (x,z,rayon) des gros objets
    grille = {}
    def libre(x, z, r):
        a, b = int(x // 8), int(z // 8)
        for i in range(a - 1, a + 2):
            for j in range(b - 1, b + 2):
                for (px, pz, pr) in grille.get((i, j), ()):
                    if (px - x) ** 2 + (pz - z) ** 2 < (pr + r) ** 2: return False
        return True
    def occuper(x, z, r): grille.setdefault((int(x // 8), int(z // 8)), []).append((x, z, r))
    BATI = json.load(open(os.path.join(ICI, 'village.json')))
    for b in BATI['batiments']:
        bx, bz = b['pos']; r = b.get('rayon', 6)
        for k in range(12): occuper(bx + np.cos(k) * r * .5, bz + np.sin(k) * r * .5, r * .6)
    for b in BATI.get('degage', []): occuper(b[0], b[1], b[2])
    for sc in json.load(open(os.path.join(ICI, 'decor.json')))['scenes']:  # les petites scènes gardent leur place
        for q in sc['poses']: occuper(sc['x'] + q[1], sc['z'] + q[2], dict(coque=3.4, barque_morte=2.8, tente=2.6, charrette=2.0, cairn=1.4).get(q[0], 1.3))
    for p in [L['phare'], L['maisonPhare'], L['falaise'], L['sommet'], L['cercle']]:
        for k in range(9): occuper(p[0] + 7 * np.cos(k * .7) * (k > 0), p[1] + 7 * np.sin(k * .7) * (k > 0), 6)
    for k in range(-2, 3): occuper(L['arrivee'][0] + k * 5, L['arrivee'][1], 4)
    def val(A, x, z): return A[int((z + 600) / C), int((x + 600) / C)]
    degage_chemin = np.where(dch < 60, dch, 60)
    def semer(nom, nombre, proba, esp, ech=(.8, 1.2), var=1, chemin=2.2, dur=True, yaw=None, essais=60, centres=None):
        """proba : champ 2D entre 0 et 1 ; esp : rayon réservé ; dur : gêne les suivants"""
        P = np.clip(proba, 0, 1) * (degage_chemin > chemin) * (np.abs(X) < 590) * (np.abs(Z) < 590); tot = P.sum(); out = []
        if tot < 1: print('RIEN pour', nom); G[nom] = np.zeros((0, 6)); return
        cum = np.cumsum(P.ravel()); tir = np.searchsorted(cum, rng.random(nombre * essais) * cum[-1]); dx, dz = rng.random((2, len(tir))) - .5; u = rng.random((len(tir), 4)); loc = {}
        for q, k in enumerate(tir):
            x, z = axe[k % N] + dx[q] * C, axe[k // N] + dz[q] * C; s = ech[0] + (ech[1] - ech[0]) * u[q, 0] ** 1.4; r = esp * s
            if dur:
                if not libre(x, z, r): continue
            else:
                a, b = int(x // 4), int(z // 4)
                if any((px - x) ** 2 + (pz - z) ** 2 < (r + pr) ** 2 for i in range(a - 1, a + 2) for j in range(b - 1, b + 2) for (px, pz, pr) in loc.get((i, j), ())): continue
                if not libre(x, z, .12): continue
                loc.setdefault((a, b), []).append((x, z, r))
            if dur: occuper(x, z, r)
            y = u[q, 1] * 2 * np.pi if yaw is None else yaw(x, z) + (u[q, 1] - .5) * 1.0
            out.append((x, z, y % (2 * np.pi), s, int(u[q, 2] * var), u[q, 3]))
            if len(out) >= nombre: break
        G[nom] = np.array(out) if out else np.zeros((0, 6)); print(f'{nom}: {len(out)}/{nombre}')
    def ajouter(nom, *a, **k):
        avant = G[nom]; semer(nom, *a, **k); G[nom] = np.vstack([avant.reshape(-1, 6), G[nom].reshape(-1, 6)])
    def ombre_des(liste):
        o = np.zeros(h.shape)
        for nom, r in liste:
            for x, z, _, s, _, _ in G.get(nom, ()):
                i, j = int((x + 600) / C), int((z + 600) / C); k = int(r * s / C) + 2; J, I = np.mgrid[max(j - k, 0):min(j + k + 1, N), max(i - k, 0):min(i + k + 1, N)]
                w = lisse(r * s * 1.15, r * s * .55, np.hypot(axe[I] - x, axe[J] - z)) * .8; o[J, I] = 1 - (1 - o[J, I]) * (1 - w)
        return ndi.gaussian_filter(o, 1.4)
    plantes_village = {}
    def jardins_village():
        """massifs au pied des murs, arbres derrière les maisons : tout ce qui rend le village touffu"""
        R = np.random.default_rng(5); jard = [tuple(j) for j in BATI.get('jardins', [])]
        def libre_ici(x, z, r):
            if np.hypot(x - 118, z - 224) < 13.5 or val(dch, x, z) < 1.3 + r: return False
            for q, b in enumerate(BATI['batiments']):
                a = np.radians(b['cap']); dx, dz = x - b['pos'][0], z - b['pos'][1]; u, w = dx * np.cos(a) - dz * np.sin(a), dx * np.sin(a) + dz * np.cos(a); X_, Z_ = dict(taverne=(5.6, 6.4), maison_a=(3.0, 3.6), maison_b=(3.1, 3.4), maison_c=(3.0, 3.0), puits=(1.6, 1.6), vigie=(2.4, 2.8))[b['modele']]
                if abs(u) < X_ + r and abs(w) < Z_ + r: return False
                if abs(u) < 1.6 + r and 0 < w < Z_ + 4: return False
                for (i, gx, gz, gc, gl, gp, _) in jard:
                    if i != q: continue
                    c = np.radians(gc); ex, ez = u - gx, w - gz; e, f = ex * np.cos(c) - ez * np.sin(c), ex * np.sin(c) + ez * np.cos(c)
                    if abs(e) < gl / 2 + r and abs(f) < gp / 2 + r: return False
            for a_ in BATI['accessoires']:
                if np.hypot(x - a_[1], z - a_[2]) < 1.5 + r: return False
            return True
        def mettre(nom, x, z, e, var, dur): plantes_village.setdefault(nom, []).append((x, z, R.random() * 6.28, e, int(R.integers(0, var)), R.random())); dur and occuper(x, z, dur)
        for b in BATI['batiments']:
            if b['modele'] in ('puits', 'vigie'): continue
            a = np.radians(b['cap']); X_, Z_ = dict(taverne=(5.9, 6.7), maison_a=(3.3, 3.9), maison_b=(3.4, 3.7), maison_c=(3.4, 3.4))[b['modele']]
            mur = []
            for k in range(150):
                c = R.random() * 2 * np.pi; s = max(abs(np.cos(c)) / X_, abs(np.sin(c)) / Z_); e = .55 + .75 * R.random(); u, w = np.cos(c) / s * (1.02 + .16 * R.random() ** 2), np.sin(c) / s * (1.02 + .16 * R.random() ** 2); x, z = b['pos'][0] + u * np.cos(a) + w * np.sin(a), b['pos'][1] - u * np.sin(a) + w * np.cos(a); nom, var, r0 = [('hibiscus', 2, .5), ('buisson', 3, .6), ('grandes_feuilles', 2, .4), ('marguerites', 1, .3), ('lupins', 1, .3), ('fougere', 2, .35)][int(R.integers(0, 6))]
                if libre_ici(x, z, .05) and all(np.hypot(x - p, z - q_) > (r0 * e + r_) * .8 for p, q_, r_ in mur): mur.append((x, z, r0 * e)); mettre(nom, x, z, e, var, 0)
        for q in range(900):
            x, z = 120 + R.normal() * 17, 226 + R.normal() * 17; nom, var, r = [('feuillu', 3, 2.6), ('palmier', 3, 1.8), ('bananier', 2, 1.5), ('feuillu', 3, 2.6), ('citronnier', 2, 2.2), ('oranger', 2, 2.2), ('buisson', 3, .8), ('hibiscus', 2, .7), ('buisson_jungle', 2, .8)][int(R.integers(0, 9))]
            if sum(len(plantes_village.get(n, ())) for n in ('feuillu', 'palmier', 'bananier', 'citronnier', 'oranger')) > 44 and r > 1: continue
            if np.hypot(x - 118, z - 224) < 40 and libre_ici(x, z, r) and libre(x, z, r): mettre(nom, x, z, .75 + .4 * R.random(), var, r)
        for n, l in plantes_village.items(): print('village', n, len(l))
    gdz, gdx = np.gradient(ndi.gaussian_filter(dist, 5)); vers_mer = lambda x, z: np.arctan2(val(gdz, x, z), -val(gdx, x, z))  # angle tel que l'axe +x du modèle regarde la mer
    sec = (dl > 4) & (dr > 6.5) & (dt > 4) & (dg > 2); plat = lisse(.62, .4, pente); prairie = lisse(.40, .56, n2) ; hors_village = lisse(29, 34, np.hypot(X - 120, Z - 226)) * (1 - lisse(9, 6, np.hypot(X - 128, Z - 284))); lisiere = lisse(.30, .46, n2)
    rond = lambda c, r: lisse(r, r * .8, np.hypot(X - c[0], Z - c[1]) + (n3 - .5) * 10)
    cer, ver, bam = rond(L['cerisaie'], 46), rond(L['verger'], 44), rond(L['bambous'], 40); special = (1 - cer) * (1 - ver)
    jungle = lisse(.42, .6, humide) * lisse(3.0, 5, h) * lisse(62, 44, h) * plat * sec; foret_n = lisse(20, 30, h + (n1 - .5) * 16) * lisse(112, 92, h) * lisse(.95, .6, pente) * sec * lisse(.75, .5, humide)
    semer('palmier', 600, lisse(1.0, 1.5, h) * lisse(5.6, 3.2, h) * lisse(.5, .3, pente) * (sec | (dg > 1)) * lisse(.33, .55, fbm(X * .02, Z * .02, 211, 3)) * hors_village * lisse(9, 24, dist), 1.55, (.75, 1.35), 4, yaw=vers_mer)
    semer('cerisier', 58, cer * sec * plat, 2.7, (.8, 1.35), 2); semer('pommier', 26, ver * sec * plat * (X > 262), 2.8, (.8, 1.25), 2); semer('oranger', 26, ver * sec * plat * (X <= 262), 2.6, (.8, 1.2), 2)
    semer('citronnier', 9, rond((58, 238), 17) * sec * plat, 2.4, (.8, 1.1), 2)
    semer('bambou', 95, bam * sec * plat * (h > 2.6), 1.5, (.8, 1.3), 3)
    semer('jungle', 760, jungle * hors_village * special * (1 - bam) * (.5 + .5 * lisse(.38, .55, n2)), 2.75, (.75, 1.5), 3, chemin=3.4)
    semer('pin', 900, foret_n * hors_village * special * (.12 + .88 * lisse(.4, .56, fbm(X * .018, Z * .018, 221, 3))), 2.1, (.7, 1.45), 3, chemin=3)
    semer('fougere_arbre', 330, lisse(.38, .6, humide) * lisse(4, 7, h) * lisse(70, 50, h) * plat * sec * special, 1.5, (.8, 1.4), 2)
    semer('bananier', 220, lisse(.34, .6, humide) * lisse(2.8, 4, h) * lisse(26, 16, h) * plat * sec * special * lisse(.45, .62, fbm(X * .03, Z * .03, 223, 2)), 1.5, (.85, 1.3), 2)
    semer('feuillu', 1050, lisse(3.0, 4.6, h) * lisse(56, 40, h) * plat * sec * special * hors_village * lisse(.72, .5, humide) * (.10 + .90 * lisse(.36, .52, n2)), 2.45, (.7, 1.5), 3, chemin=3.0)
    semer('rocher', 860, sec * (d > 3) * (h > .4) * (.02 + lisse(.4, .9, pente) + .6 * lisse(60, 100, h) + .12 * lisse(.62, .7, n3)) * hors_village * special, 1.6, (.45, 2.6), 4, chemin=2.8)
    ajouter('rocher', 95, lisse(.7, 1.1, h) * lisse(3.4, 2.4, h) * (dist > 0) * lisse(.6, .4, pente) * lisse(.50, .64, fbm(X * .022, Z * .022, 261, 3)) * hors_village, 1.5, (.35, 1.7), 4, chemin=2.4)
    ajouter('palmier', 300, ombre_des([('palmier', 6.5)]) * lisse(1.3, 1.8, h) * lisse(5.6, 3.6, h) * lisse(.5, .3, pente) * hors_village, 1.0, (.34, .62), 4, yaw=vers_mer)
    semer('rocher_mer', 90, (dist < -2) * (dist > -34) * lisse(.35, .8, cf), 3, (.8, 3.2), 4, chemin=0)
    pied = ombre_des([('feuillu', 4.6), ('palmier', 2.6), ('pin', 3.0), ('cerisier', 4.2), ('rocher', 2.4)]); semer('buisson', 2600, lisse(2.6, 3.6, h) * lisse(85, 65, h) * plat * sec * hors_village * (1 - .75 * cer) * (.03 + .55 * pied + .55 * lisse(.44, .6, fbm(X * .05, Z * .05, 231, 3))), .8, (.7, 1.5), 3, chemin=1.9)
    semer('buisson_jungle', 2100, jungle * hors_village * (.35 + .65 * lisse(.4, .6, n3)), .8, (.7, 1.5), 2, chemin=1.9)
    jardins_village()
    semer('buisson_baies', 110, lisse(3, 4.5, h) * lisse(40, 30, h) * plat * sec * hors_village * lisse(.4, .55, n2), 1.0, (.9, 1.4), 1, chemin=2.2)
    semer('bois_flotte', 135, lisse(.5, .9, h) * lisse(2.4, 1.7, h) * (dist > 2) * (dg > 4) * lisse(.3, .15, pente), 1.3, (.7, 1.5), 2, chemin=1)
    # haut de plage : une vraie lisière de buissons bas et d'hibiscus entre le sable et la forêt
    lis = lisse(1.4, 2.0, h) * lisse(4.6, 3.4, h) * lisse(.6, .4, pente) * hors_village * (dist > 6) * (1 - use); ajouter('buisson', 620, lis * (.15 + .85 * lisse(.42, .58, fbm(X * .045, Z * .045, 263, 3))), .8, (.45, 1.0), 3, chemin=1.9)
    cime = rond(L['sommet'][:1] + L['sommet'][-1:], 26) * lisse(.75, .5, pente); ajouter('buisson', 14, cime, .8, (.4, .7), 3, chemin=2.0); ajouter('rocher', 18, cime, 1.2, (.22, .75), 4, chemin=2.2)
    fo = lisse(.3, .55, humide) * lisse(3, 4.5, h) * lisse(85, 65, h) * lisse(.8, .55, pente) * sec
    ombre = ombre_des([('jungle', 5.5), ('feuillu', 4.2), ('pin', 2.6), ('cerisier', 4), ('pommier', 3.4), ('oranger', 3.2), ('fougere_arbre', 2.6), ('palmier', 2.0), ('bananier', 1.8), ('bambou', 2.2), ('citronnier', 3)]); bord = np.clip(4 * ombre * (1 - ombre), 0, 1)
    semer('fougere', 9000, (fo + .35 * lisse(3, 4, h) * lisse(85, 65, h) * plat * sec) * (.06 + .94 * np.clip(ombre * 1.5, 0, 1)) * hors_village, .55, (.7, 1.6), 2, dur=False, chemin=1.5)
    semer('fougere_bleue', 1500, fo * lisse(.45, .65, fbm(X * .025, Z * .025, 241, 3)), .55, (.7, 1.5), 1, dur=False, chemin=1.5)
    semer('grandes_feuilles', 2600, jungle * (.2 + .8 * ombre), .7, (.8, 1.6), 2, dur=False, chemin=1.7)
    pre = lisse(2.7, 3.6, h) * lisse(80, 60, h) * plat * sec
    semer('herbe', 10500, pre * (1 - .55 * ombre) * (1 - use) * (.25 + .75 * lisse(.38, .6, n3)), .42, (.8, 1.5), 2, dur=False, chemin=1.4); semer('herbe_seche', 7600, (1.5 * lisse(1.2, 1.9, h) * lisse(4.6, 3.4, h) * (.12 + .88 * lisse(.44, .60, fbm(X * .07, Z * .07, 265, 3))) * lisse(6, 13, dist) + .42 * lisse(45, 70, h) * (.2 + .8 * n3)) * lisse(.95, .6, pente) * sec, .42, (.7, 1.6), 1, dur=False, chemin=1.4)
    semer('hibiscus', 1000, lisse(2.3, 3.2, h) * lisse(38, 28, h) * plat * sec * (.35 * pied + lisse(.52, .66, fbm(X * .035, Z * .035, 251, 2))) * hors_village, .75, (.8, 1.3), 2, chemin=1.8)
    semer('marguerites', 4000, pre * (1 - ombre) * (.06 + .94 * lisse(.50, .64, fbm(X * .04, Z * .04, 253, 2))) * (1 - use), .34, (.8, 1.4), 1, dur=False, chemin=1.4)
    semer('lupins', 3600, lisse(8, 14, h) * lisse(85, 66, h) * plat * sec * (1 - ombre) * (.05 + .95 * lisse(.48, .62, fbm(X * .035, Z * .035, 255, 2))) * (1 - use), .34, (.8, 1.4), 1, dur=False, chemin=1.4)
    ajouter('marguerites', 210, cime * lisse(.42, .56, fbm(X * .09, Z * .09, 267, 2)), .34, (.7, 1.2), 1, dur=False, chemin=1.3); ajouter('lupins', 70, cime * lisse(.50, .62, fbm(X * .08, Z * .08, 269, 2)), .4, (.6, .9), 1, dur=False, chemin=1.4); ajouter('herbe_seche', 170, cime, .45, (.6, 1.2), 1, dur=False, chemin=1.4);
    for nom_, l_ in plantes_village.items(): G[nom_] = np.vstack([G[nom_].reshape(-1, 6), np.array(l_, float)])
    greve = lisse(.15, .4, h) * lisse(2.4, 1.6, h) * lisse(.35, .2, pente) * (dist > 0)
    semer('galet', 620, greve + .0012 * (h > 60) + .3 * (np.abs(dl) < 4), .3, (.7, 1.3), 3, dur=False, chemin=.5); ajouter('galet', 40, cime, .3, (1.0, 1.8), 3, dur=False, chemin=.6); semer('coquillage', 170, greve * (h < 1.6), .4, (.8, 1.3), 1, dur=False, chemin=.4); semer('coquille', 170, greve * (h < 1.6), .4, (.8, 1.3), 1, dur=False, chemin=.4)
    semer('etoile', 90, greve * (h < .9), .5, (.8, 1.3), 2, dur=False, chemin=.4)

    # cachettes à creuser : près d'un repère, sur sol meuble
    cach = []
    for (nom, x, z) in [('plage', -224, 316), ('cercle', -222, 66), ('sommet', LIEUX['sommet'][0] + 3, LIEUX['sommet'][1] + 2), ('lac', 70, 40), ('cerisaie', 168, -168), ('phare', 318, -338), ('lagune', 300, 244), ('falaise', -352, -112), ('ilot', 432, 318)]:
        best = None
        for q in range(4000):
            if best is not None and q > 900: break
            r = (14 + q * .006) * np.sqrt(rng.random()); a = rng.random() * 6.283; px, pz = x + r * np.cos(a) , z + r * np.sin(a)
            if val(pente, px, pz) < .38 and val(h, px, pz) > .9 and libre(px, pz, 1.2) and val(dch, px, pz) > 1.2 and val(dl, px, pz) > 1.5 and (best is None or r < best[2]): best = (px, pz, r)
        if best is None: print('cachette impossible', nom, float(val(h, x, z)), float(val(pente, x, z)), float(val(dch, x, z))); continue
        cach.append(dict(nom=nom, x=round(best[0], 2), z=round(best[1], 2)));

    # ------------------------------------------------------------ écriture
    os.makedirs(SORTIE, exist_ok=True); 
    def ecrire(nom, a):
        with open(os.path.join(SORTIE, nom), 'wb') as f: f.write(gzip.compress(a.tobytes(), 9, mtime=0))
    ecrire('relief.binz', np.clip((h + 50) / 250 * 65535, 0, 65535).astype('<u2'))
    ecrire('cote.binz', np.clip(dist * 100, -32000, 32000)[::2, ::2].astype('<i2'))
    bio = np.stack([sable, humide, use, np.clip(ombre, 0, 1)], -1); ecrire('biome.binz', (np.clip(bio[:1024, :1024], 0, 1) * 255).astype('u1'))
    ao = np.clip(ouvert, 0, 1)[::4, ::4]; ecrire('ouvert.binz', (ao[:256, :256] * 255).astype('u1'))
    ordre, blob = [], []
    for nom, A in G.items():
        ordre.append([nom, len(A)]);
        if len(A) == 0: continue
        B = np.zeros((len(A), 4), '<u2'); B[:, 0] = np.clip((A[:, 0] + 600) / 1200 * 65535, 0, 65535); B[:, 1] = np.clip((A[:, 1] + 600) / 1200 * 65535, 0, 65535)
        B[:, 2] = (A[:, 2] / (2 * np.pi) * 255).astype(int) * 256 + np.clip(A[:, 3] * 60, 0, 255).astype(int); B[:, 3] = A[:, 4].astype(int) * 256 + (A[:, 5] * 255).astype(int); blob.append(B)
    ecrire('nature.binz', np.vstack(blob))
    r2 = lambda p, e: [[round(float(a), 2), round(float(c), 2), round(float(b), 2)] for (a, b), c in zip(p, e)]
    info = dict(n=N, taille=TAILLE, hmin=-50, hmax=200, nature=ordre, lieux={k: [round(float(v[0]), 2), round(float(bilin(h, v[0], v[1])), 2), round(float(v[1]), 2)] for k, v in LIEUX.items()}, altLac=ALT_LAC,
                riviere=r2(riviere[::3], er[::3]), torrent=r2(torrent[::3], et[::3]), pont=dict(x=float(pont[0]), z=float(pont[1]), y=float(bilin(h, *pA)), angle=float(np.arctan2(nr[0], nr[1]))),
                cachettes=cach, chemins={k: r2(v[::6], bilin(h, v[::6, 0], v[::6, 1])) for k, v in chemins.items()})
    json.dump(info, open(os.path.join(SORTIE, 'ile.json'), 'w'), separators=(',', ':'))
    print('sommet', LIEUX['sommet'], alt_s, 'pont', info['pont'], 'total', sum(len(a) for a in G.values()))
    ang = np.degrees(np.arctan2(terre.nonzero()[0] - 512, terre.nonzero()[1] - 512)); print('île : x', X[dist > 0].min(), X[dist > 0].max(), 'z', Z[dist > 0].min(), Z[dist > 0].max())

    if '--apercu' in sys.argv:
        from PIL import Image, ImageDraw
        nx, nz = -gx_, -gz_; l = np.sqrt(nx ** 2 + nz ** 2 + 1); lum = np.clip((nx * -.5 + nz * -.5 + .75) / l, 0, 1.2)
        rgb = np.stack([melange(120, 70, humide), melange(165, 135, humide), melange(80, 60, humide)], -1); rk = lisse(.7, 1.1, pente)[..., None]; rgb = melange(rgb, np.array([135, 125, 115.]), rk)
        rgb = melange(rgb, np.array([236, 214, 160.]), sable[..., None]); rgb = melange(rgb, np.array([190, 150, 100.]), (use * .9)[..., None]); rgb *= (.35 + .75 * lum)[..., None]; rgb *= (1 - .35 * ombre)[..., None]
        pf = np.clip(-h / 26, 0, 1)[..., None]; rgb = np.where(mer[..., None], melange(np.array([120, 235, 220.]), np.array([12, 80, 160.]), np.sqrt(pf)), rgb); rgb = np.where(((dl < 0) | (dr < 4))[..., None], np.array([60, 160, 200.]), rgb); rgb = np.where(((dg < 0) & (h < 0))[..., None], np.array([140, 230, 215.]), rgb)
        im = Image.fromarray(np.clip(rgb, 0, 255).astype('u1')); dr_ = ImageDraw.Draw(im); P = lambda x, z: ((x + 600) / C, (z + 600) / C)
        for nom, col in [('jungle', '#1d5c2a'), ('pin', '#27504a'), ('feuillu', '#5d9a35'), ('palmier', '#9ed04a'), ('cerisier', '#ff9ec4'), ('pommier', '#e03c30'), ('oranger', '#ff9020'), ('bambou', '#b0e060'), ('rocher', '#777777'), ('rocher_mer', '#555555'), ('citronnier', '#ffff40')]:
            for x, z, _, s, _, _ in G[nom]: a, b = P(x, z); dr_.ellipse([a - 2 * s, b - 2 * s, a + 2 * s, b + 2 * s], fill=col)
        for b in BATI['batiments']: a, c = P(*b['pos']); dr_.rectangle([a - 4, c - 4, a + 4, c + 4], fill='#d04020')
        for k, v_ in LIEUX.items(): a, b = P(*v_); dr_.text((a + 5, b - 5), k, fill='white')
        for c in cach: a, b = P(c['x'], c['z']); dr_.line([a - 4, b - 4, a + 4, b + 4], fill='red', width=2); dr_.line([a - 4, b + 4, a + 4, b - 4], fill='red', width=2)
        im.save(sys.argv[sys.argv.index('--apercu') + 1])

if __name__ == '__main__': main()
