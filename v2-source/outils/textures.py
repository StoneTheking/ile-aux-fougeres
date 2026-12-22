"""Textures du jeu, toutes dessinées par code et répétables sans raccord.
Usage : python outils/textures.py [nom ...]   (sans argument : tout)"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

SORTIE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'textures')
os.makedirs(SORTIE, exist_ok=True)

def grille(n): a = np.arange(n) / n; return np.meshgrid(a, a)

def bruit_p(u, v, f, g):
    """bruit de gradient périodique, f cellules par tuile"""
    r = np.random.default_rng(g); a = r.random((f, f)) * 2 * np.pi; gx, gy = np.cos(a), np.sin(a)
    x, y = u * f, v * f; i, j = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - i, y - j
    s = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    d = lambda di, dj: gx[(j + dj) % f, (i + di) % f] * (fx - di) + gy[(j + dj) % f, (i + di) % f] * (fy - dj)
    return ((d(0, 0) * (1 - s(fx)) + d(1, 0) * s(fx)) * (1 - s(fy)) + (d(0, 1) * (1 - s(fx)) + d(1, 1) * s(fx)) * s(fy)) * 1.5

def fbm(u, v, f, g, o=4, gain=.5):
    t = 0; a = 1; n = 0
    for k in range(o): t = t + a * bruit_p(u, v, f * 2 ** k, g + k); n += a; a *= gain
    return t / n

def norme(a, bas=.5, haut=99.5): lo, hi = np.percentile(a, [bas, haut]); return np.clip((a - lo) / (hi - lo), 0, 1)
def lisse(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def sauver(nom, canaux, **k): Image.fromarray((np.clip(np.stack(canaux, -1), 0, 1) * 255 + .5).astype('u1')).save(os.path.join(SORTIE, nom), lossless=True, exact=True, method=6, quality=100); print(nom, os.path.getsize(os.path.join(SORTIE, nom)) // 1024, 'Ko')

def voronoi(u, v, f, g, k=2, alea=.9):
    r = np.random.default_rng(g); p = r.random((f, f, 2)) * alea + (1 - alea) / 2; x, y = u * f, v * f; i, j = np.floor(x).astype(int), np.floor(y).astype(int); D = []
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1): q = p[(j + dj) % f, (i + di) % f]; D.append(np.hypot(i + di + q[..., 0] - x, j + dj + q[..., 1] - y))
    D = np.sort(np.stack(D), 0); return D[:k]

def bruit():
    u, v = grille(256); sauver('bruit.webp', [norme(fbm(u, v, 4, 1, 5)), norme(fbm(u, v, 8, 20, 4)), norme(fbm(u, v, 24, 40, 3))])

def coups(n, nb, long, larg, angle, dang, g, courbure=0.):
    """champ de coups de pinceau : chaque trait a sa valeur, avec des poils visibles"""
    r = np.random.default_rng(g); im = np.full((n, n), .5, 'f4'); ht = np.zeros((n, n), 'f4')
    for _ in range(nb):
        cx, cy = r.random(2) * n; a = angle + (r.random() - .5) * dang; l = long * (.6 + .8 * r.random()); w = larg * (.6 + .8 * r.random()); val = r.random(); R = int(max(l, w)) + 2
        yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; s = xx * math.cos(a) + yy * math.sin(a); t = -xx * math.sin(a) + yy * math.cos(a) + courbure * s * s / l
        m = lisse(1.0, .75, np.abs(t) / w * (1 + .25 * np.sin(s * .2 + val * 9))) * lisse(1, .8, np.abs(s) / l); poil = .5 + .5 * np.sin(t * 2.6 + val * 30 + np.sin(s * .05) * 2); m = m * (.55 + .45 * poil)
        J, I = (int(cy) + yy) % n, (int(cx) + xx) % n; im[J, I] = im[J, I] * (1 - m) + val * m
    return im

def sol():
    n = 512; u, v = grille(n)
    ond = np.sin((v * 22 + fbm(u, v, 4, 60, 3) * 2.6) * 2 * np.pi); grain = np.random.default_rng(3).random((n, n)); sable = .55 + .2 * ond * lisse(-.3, .5, fbm(u, v, 3, 66, 2)) + .3 * (ndi.gaussian_filter(grain, .7, mode='wrap') - .5)
    gz = coups(n, 5200, 15, 2.6, -math.pi / 2, 1.5, 5, .25); gz = .7 * gz + .3 * norme(fbm(u, v, 6, 70, 3))
    d = voronoi(u + fbm(u, v, 6, 80, 3) * .05, v + fbm(u, v, 6, 83, 3) * .05, 7, 85); fis = lisse(.0, .055, d[1] - d[0]); facettes = coups(n, 900, 42, 13, .35, .9, 9); roche = np.clip(.62 * facettes + .25 + .2 * norme(fbm(u, v, 5, 90, 5)), 0, 1) * (.62 + .38 * fis)
    sauver('sol.webp', [norme(sable), norme(gz), norme(roche)])

def objet():
    n = 512; u, v = grille(n)
    # bois : fibres selon v (vertical), quelques noeuds
    w = u + fbm(u, v, 3, 100, 3) * .05; fibre = np.sin((w * 26 + .7 * bruit_p(u, v, 2, 103)) * 2 * np.pi) * .5 + .5; r = np.random.default_rng(8); fin = ndi.gaussian_filter(r.random((n, n)), (26, .8), mode='wrap'); bois = .45 * norme(fin) + .3 * fibre ** 2 + .25 * norme(fbm(u * 1., v, 4, 107, 3))
    peint = coups(n, 2600, 26, 7, .5, 2.2, 12, .1); tissu = .5 + .25 * np.sin(u * 128 * 2 * np.pi) * np.sin(v * 128 * 2 * np.pi) + .35 * (norme(fbm(u, v, 8, 111, 3)) - .5)
    sauver('objet.webp', [norme(bois), norme(peint), np.clip(tissu, 0, 1)])

def eau():
    n = 512; u, v = grille(n); h = np.zeros((n, n)); r = np.random.default_rng(17)
    for _ in range(46):  # petites vagues croisées, périodiques
        kx, ky = r.integers(-13, 14), r.integers(-13, 14); k = math.hypot(kx, ky)
        if k < 3: continue
        s = np.sin((u * kx + v * ky + r.random()) * 2 * np.pi + 1.2 * fbm(u, v, 3, 130 + _, 2)); h += (.5 * (s + 1)) ** 2.2 / k
    h = norme(h); dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * n / 2 / 26; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * n / 2 / 26
    sauver('eau.webp', [.5 + dx * .5, .5 + dy * .5, h])

def ecume():
    n = 512; u, v = grille(n); qx, qy = fbm(u, v, 3, 140, 3) * .10, fbm(u, v, 3, 145, 3) * .10
    d = voronoi(u + qx, v + qy, 6, 150); e = d[1] - d[0]; larg = .035 + .05 * norme(fbm(u, v, 5, 155, 3)); toile = lisse(larg, larg * .35, e) * lisse(.32, .5, norme(fbm(u, v, 4, 158, 3)))
    d2 = voronoi(u + qx * 1.6, v + qy * 1.6, 15, 160); d3 = voronoi(u + qx, v + qy, 34, 163); dent = np.maximum(lisse(.24, .06, d2[1] - d2[0]), .75 * lisse(.26, .05, d3[1] - d3[0])) * (.55 + .45 * norme(fbm(u, v, 6, 165, 3)))
    c1 = voronoi(u + qx * .8, v + qy * .8, 8, 170); c2 = voronoi(u - qy * .8, v + qx * .8, 11, 175); ca = np.maximum(np.clip(1 - (c1[1] - c1[0]) * 3.2, 0, 1) ** 4, .7 * np.clip(1 - (c2[1] - c2[0]) * 3.2, 0, 1) ** 4)
    sauver('ecume.webp', [ndi.gaussian_filter(toile, .7, mode='wrap'), ndi.gaussian_filter(dent, .6, mode='wrap'), ca])

def nuages():
    """cumulus peints : volumes en choux-fleurs plats, contour net d'un côté, effiloché de l'autre"""
    n = 1024; u, v = grille(n); r = np.random.default_rng(21); h = np.zeros((n, n), 'f4')
    def pastille(cx, cy, rad, ht):
        R = int(rad) + 1; yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; q = np.hypot(xx, yy) / rad; m = np.sqrt(np.clip(1 - q * q, 0, 1)) * ht; J, I = (int(cy) + yy) % n, (int(cx) + xx) % n; h[J, I] = np.maximum(h[J, I], m)
    for _ in range(15):
        cx, cy = r.random(2) * n; L = r.uniform(50, 135); a = r.random() * .5 - .25
        for k in range(int(26 + L * .4)):
            t = r.normal() * .42; e = 1 - min(abs(t), 1) ** 1.6; x = cx + math.cos(a) * t * L * 1.7 + r.normal() * L * .1; y = cy + math.sin(a) * t * L * 1.7 + r.normal() * L * .22 * e; rad = L * (.10 + .34 * r.random() * max(e, .15)); pastille(x, y, max(rad, 5), rad / 60)
    q = np.stack([(np.mgrid[0:n, 0:n][0] + fbm(u, v, 12, 180, 4) * 22) % n, (np.mgrid[0:n, 0:n][1] + fbm(u, v, 12, 190, 4) * 22) % n]); h = ndi.map_coordinates(h, q, order=1, mode='wrap'); dens = np.clip(ndi.gaussian_filter(h, 2, mode='wrap') * 1.15 - .05 * norme(fbm(u, v, 20, 195, 3)), 0, 1)
    voile = norme(fbm(u * 1.0, v + fbm(u, v, 3, 200, 3) * .12, 3, 205, 6, .55)); voile = lisse(.52, .95, voile) * (.6 + .4 * norme(fbm(u, v * 1., 16, 210, 3)))
    rel = norme(fbm(u, v, 5, 220, 5)); sauver('nuages.webp', [dens, voile, rel])

def cumulus():
    """bande de cumulus vus de profil : base plate, choux-fleurs empilés ; R densité, G et B relief pour l'éclairage"""
    W, H = 2048, 512; r = np.random.default_rng(31); z = np.full((H, W), -1e3, 'f4'); nx = np.zeros((H, W), 'f4'); ny = np.zeros((H, W), 'f4'); pr = np.full((H, W), -1e3, 'f4')
    def boule(cx, cy, R, prof):
        m = int(R) + 2; yy, xx = np.mgrid[int(cy) - m:int(cy) + m + 1, int(cx) - m:int(cx) + m + 1]; ok = (yy >= 0) & (yy < H); yy, xx = yy[ok], xx[ok]; dx, dy = (xx - cx) / R, (yy - cy) / R; q = dx * dx + dy * dy; k = q < 1; yy, xx, dx, dy, q = yy[k], xx[k] % W, dx[k], dy[k], q[k]; h = np.sqrt(1 - q) * R + prof; up = h > pr[yy, xx]; pr[yy[up], xx[up]] = h[up]; nx[yy[up], xx[up]] = dx[up]; ny[yy[up], xx[up]] = -dy[up]; z[yy[up], xx[up]] = 1
    for i in range(11):
        cx = (i + r.random() * .8) / 11 * W; base = H * (.90 - .10 * r.random()); L = r.uniform(70, 210) * (1.3 if i % 3 == 0 else .8); ht = L * r.uniform(.75, 1.35)
        for k in range(int(70 + L * .8)):
            t = r.normal() * .40; e = max(0, 1 - abs(t) ** 1.5); y = r.random() ** 1.3 * ht * e * (.55 + .45 * math.sin(t * 7 + i) ** 2); R = L * (.10 + .20 * r.random()) * (.45 + .55 * e); boule(cx + t * L * 1.15, min(base - y - R * .25, base - R * .55), R, r.random() * L * .25 - y * .12)
        for k in range(12): boule(cx + r.normal() * L * .75, base - r.random() * 14, 10 + 18 * r.random(), -10)
    d = (z > 0).astype('f4'); u, v = np.meshgrid(np.arange(W) / W, np.arange(H) / H); f = lambda a, s: ndi.gaussian_filter(a, s, mode=('nearest', 'wrap'))
    ex, ey = (fbm(u, v * .25, 40, 300, 3) * 13, fbm(u, v * .25, 40, 310, 3) * 13); co = np.stack([np.clip(np.arange(H)[:, None] + ey, 0, H - 1), (np.arange(W)[None] + ex) % W]); g = lambda a: ndi.map_coordinates(a, co, order=1, mode='wrap'); d, nx, ny = g(f(d, 1.6)), g(f(nx, 2.6)), g(f(ny, 2.6)); d *= lisse(0, .05, v) * lisse(1., .93, v)
    sauver('cumulus.webp', [d, .5 + .5 * nx, .5 + .5 * ny])

# ---------------------------------------------------------------- atlas de feuillage
CELL, SS = 512, 2
class Case:
    def __init__(s): s.n = CELL * SS; s.im = Image.new('RGBA', (s.n, s.n), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def poly(s, pts, col): s.d.polygon([(p[0] * s.n, p[1] * s.n) for p in pts], fill=tuple(int(max(0, min(1, c)) * 255) for c in col) + (255,))
    def trait(s, pts, col, w): s.d.line([(p[0] * s.n, p[1] * s.n) for p in pts], fill=tuple(int(max(0, min(1, c)) * 255) for c in col) + (255,), width=max(1, int(w * s.n)), joint='curve')
    def feuille(s, x, y, a, l, w, c, forme='ovale', nervure=True, creux=0.):
        """feuille à deux tons autour de sa nervure ; (x, y) = attache, a = direction"""
        ts = np.linspace(0, 1, 13); ca, sa = math.cos(a), math.sin(a)
        prof = {'ovale': lambda t: math.sin(math.pi * t ** .8) ** .8, 'pointe': lambda t: math.sin(math.pi * t ** .62) * (1 - t * .15), 'lance': lambda t: math.sin(math.pi * t ** .5) ** .9 * (1 - .35 * t), 'ronde': lambda t: math.sin(math.pi * t) ** .55}[forme]
        axe = lambda t: (t * l, creux * l * t * t); pt = lambda px, py: (x + ca * px - sa * py, y + sa * px + ca * py)
        A = [pt(axe(t)[0], axe(t)[1] - prof(t) * w) for t in ts]; B = [pt(axe(t)[0], axe(t)[1] + prof(t) * w) for t in ts]; M = [pt(*axe(t)) for t in ts]
        k = 1.12 if sa * 1 + ca * .4 < .3 else .92; s.poly(A + M[::-1], [q * k for q in c]); s.poly(B + M[::-1], [q * (.86 if k > 1 else 1.06) for q in c])
        if nervure: s.trait(M[:-1], [q * 1.22 for q in c], .0035)
    def fini(s): return s.im.resize((CELL, CELL), Image.LANCZOS)

def touffe(r, nb, l, w, forme, rayon, tons, creux=.12):
    c = Case()
    for k in range(nb):
        f = k / nb; rr = rayon * math.sqrt(r.random()) * (1 - .25 * f); a = r.random() * 2 * math.pi; x, y = .5 + rr * math.cos(a), .5 + rr * math.sin(a); d = a + (r.random() - .5) * 1.4 if rr > .1 else r.random() * 6.28
        t = tons[0] + (tons[1] - tons[0]) * (f * .7 + .3 * r.random()) - .10 * (y - .5); c.feuille(x - math.cos(d) * l * .4, y - math.sin(d) * l * .4, d, l * (.75 + .5 * r.random()), w * (.8 + .4 * r.random()), (t * .97, t, t * .88), forme, creux=creux * (r.random() - .5) * 2)
    return c.fini()

def feuillage():
    r = np.random.default_rng(77); C = [None] * 16
    C[0] = touffe(r, 105, .19, .052, 'ovale', .36, (.42, .98)); C[1] = touffe(r, 62, .29, .062, 'pointe', .33, (.36, .98), .3)
    # fleurs de cerisier
    c = Case()
    for k in range(150):
        rr = .41 * math.sqrt(r.random()); a = r.random() * 6.283; x, y = .5 + rr * math.cos(a), .5 + rr * math.sin(a); t = .66 + .34 * k / 150; R = .034 + .02 * r.random(); a0 = r.random() * 6
        for p in range(5): b = a0 + p * 1.2566; c.feuille(x, y, b, R * 1.3, R * .48, (t, t * .93, t * .96), 'ronde', False)
        c.d.ellipse([(x - .006) * c.n, (y - .006) * c.n, (x + .006) * c.n, (y + .006) * c.n], fill=(int(235 * t), int(120 * t), int(140 * t), 255))
    C[2] = c.fini()
    # aiguilles de pin
    c = Case()
    for k in range(26):
        rr = .34 * math.sqrt(r.random()); a = r.random() * 6.283; x, y = .5 + rr * math.cos(a), .5 + rr * math.sin(a); base = .42 + .55 * k / 26
        for q in range(34): b = q / 34 * 6.283 + r.random() * .2; l = .10 + .05 * r.random(); t = base * (.8 + .3 * r.random()); c.feuille(x, y, b, l, .0052, (t * .95, t, t * .95), 'lance', False)
    C[3] = c.fini()
    def fronde(nb, larg, w, forme, retombe, ton, pointe=.0, bas=.03):
        c = Case(); c.trait([(.5, 1), (.5, .02)], (ton * .95, ton * .85, ton * .6), .014)
        for k in range(nb):
            t = bas + (1 - bas) * k / (nb - 1); L = larg * (math.sin(math.pi * min(t * .86 + .12, 1)) ** .7) * (1 - .15 * t) + pointe
            for sgn in (-1, 1):
                a = -math.pi / 2 + sgn * (1.18 - .62 * t); tt = ton * (.78 + .3 * r.random()); c.feuille(.5, 1 - t * .97, a, max(L, .03), w, (tt * .96, tt, tt * .85), forme, True, creux=sgn * retombe)
        return c.fini()
    c = Case(); nb = 25
    for k in range(nb):  # palme charnue : folioles larges, coeur vert profond, bord doré
        t = .04 + .96 * k / (nb - 1); L = .50 * (math.sin(math.pi * min(t * .80 + .20, 1)) ** .62) * (1 - .10 * t) + .03
        for s in (-1, 1):
            a = -math.pi / 2 + s * (1.22 - .70 * t); y = 1 - t * .96; v = .9 + .2 * r.random(); g = .86 if s > 0 else 1.
            c.feuille(.5, y, a, L * (.92 + .12 * r.random()), .031, (.80 * v * g, .66 * v * g, .16), 'lance', False, creux=s * .26)
            c.feuille(.5, y, a, L * .86, .0255, (.36 * v * g, .56 * v * g, .13), 'lance', False, creux=s * .26); c.feuille(.5, y, a, L * .70, .017, (.17 * v * g, .42 * v * g, .15), 'lance', True, creux=s * .26)
    c.trait([(.5, 1), (.5, .03)], (.74, .66, .28), .018); C[4] = c.fini()
    # fougère : pennes elles-mêmes découpées
    def fougere(nb, larg, fin):
        c = Case(); c.trait([(.5, 1), (.5, .02)], (.62, .56, .38), .010)
        for k in range(nb):
            t = k / (nb - 1); L = larg * (1 - t) ** .75 * min(1, .4 + t * 4) + .015
            for s in (-1, 1):
                a = -math.pi / 2 + s * (1.30 - .40 * t); tt = .72 + .26 * r.random(); x, y = .5, 1 - t * .97; m = max(int(L / fin), 3)
                for q in range(m):  # dents de part et d'autre de la penne
                    d = (q + .3) / m * L; dy = s * .16 * d * d / max(L, .01); px, py = x + math.cos(a) * d - math.sin(a) * dy, y + math.sin(a) * d + math.cos(a) * dy; ll = fin * 1.5 * (1 - .8 * q / m)
                    for e in (-1, 1): c.feuille(px, py, a + e * .85, ll, fin * .42, (tt * .92 * (1 + .08 * e), tt * (1 + .08 * e), tt * .8), 'pointe', False)
                c.feuille(x, y, a, L * 1.02, fin * .55, (tt * .96, tt, tt * .84), 'lance', True, creux=s * .16)
        return c.fini()
    C[5] = fougere(17, .47, .045); C[15] = fougere(26, .46, .030)
    # bananier : grand limbe déchiré
    c = Case();
    for k in range(46):
        t = k / 45;
        for s in (-1, 1): W = .30 * math.sin(math.pi * (t * .93 + .05) ** .7) ** .6; g = r.random() < .16; tt = .74 + .2 * r.random(); y = 1 - t * .97; h = .030 if not g else .012; c.poly([(.5, y + h * .5), (.5 + s * W, y + h * .5 - W * .32), (.5 + s * W * 1.01, y - h * .55 - W * .32), (.5, y - h * .6)], (tt * .95 * (1.06 if s < 0 else .9), tt * (1.06 if s < 0 else .9), tt * .72))
    c.trait([(.5, 1), (.5, .02)], (.98, 1, .72), .018); C[6] = c.fini()
    C[7] = touffe(r, 54, .27, .021, 'lance', .33, (.45, 1.), .3)
    # grande feuille échancrée
    c = Case();
    for s in (-1, 1):
        for k in range(9):
            t = k / 8; a = -math.pi / 2 + s * (2.5 - 2.25 * t); L = .30 + .24 * t - .12 * t * t; tt = (.88 if s < 0 else .74) + .06 * (k % 2); c.feuille(.5, .72 - .22 * t, a, L * (1.02 if s else 1), .058 + .02 * t, (tt * .93, tt, tt * .8), 'ronde', True, creux=-s * .12)
    c.trait([(.5, 1), (.5, .12)], (.95, 1, .8), .012); C[8] = c.fini()
    def herbe(nb, w, seche):
        c = Case()
        for k in range(nb):
            x = .5 + r.normal() * .13; a = -math.pi / 2 + (x - .5) * 1.5 + r.normal() * .16; l = .55 + .42 * r.random(); t = (.55 + .45 * k / nb); cr = (x - .5) * .9 + r.normal() * .1; c.feuille(x, 1.0, a, l, w * (.7 + .6 * r.random()), (t, t * .99, t * .82), 'lance', False, creux=cr)
            if seche and r.random() < .5:
                ex, ey = x + math.cos(a) * l - math.sin(a) * cr * l, 1 + math.sin(a) * l + math.cos(a) * cr * l
                for q in range(7): c.feuille(ex, ey + q * .014, a + (q % 2 - .5) * 1.0, .035, .007, (min(t * 1.25, 1), t * 1.1, t * .85), 'ovale', False)
        return c.fini()
    C[9] = herbe(38, .0125, False); C[10] = herbe(44, .0065, True)
    c = Case(); c.trait([(.5 + .02 * math.sin(k * .8), k / 24) for k in range(25)], (.6, .5, .36), .012)
    for k in range(30): t = k / 30; s = 1 if k % 2 else -1; tt = .62 + .36 * r.random(); c.feuille(.5 + .02 * math.sin(t * 19), t, math.pi / 2 - s * (1.0 + .3 * r.random()), .17 + .07 * r.random(), .042, (tt * .93, tt, tt * .8), 'pointe', True)
    C[11] = c.fini()
    c = Case()
    for k in range(15): a = k / 15 * 6.283; tt = .93 + .07 * (k % 2); c.feuille(.5, .5, a, .46, .068, (tt, tt, tt * .97), 'ovale', False)
    c.d.ellipse([.36 * c.n, .36 * c.n, .64 * c.n, .64 * c.n], fill=(246, 190, 44, 255)); c.d.ellipse([.40 * c.n, .38 * c.n, .56 * c.n, .52 * c.n], fill=(255, 216, 84, 255)); C[12] = c.fini()
    c = Case(); c.trait([(.5, 1), (.5, .1)], (.42, .60, .28), .02)
    for k in range(130): t = (k / 130); y = .80 - .76 * t; W = .15 * (1 - t) ** .6 + .02; a = r.random() * 6.28; x = .5 + math.cos(a) * W; tt = .72 + .28 * r.random(); pal = t; c.feuille(x, y, -math.pi / 2 + math.cos(a) * .8, .07 * (1 - .5 * t), .021, (tt * (.62 + .2 * pal), tt * (.5 + .25 * pal), tt * 1.), 'ronde', False)
    for k in range(9): a = -math.pi / 2 + (k - 4) * .36; c.feuille(.5, .97, a, .30, .03, (.40, .62, .30), 'pointe')
    C[13] = c.fini()
    c = Case()
    for k in range(5): a = k * 1.2566 + .3; c.feuille(.5, .5, a, .47, .17, (1, .97, .97), 'ronde', True, creux=.1); c.feuille(.5, .5, a, .17, .055, (.62, .25, .35), 'pointe', False)
    c.trait([(.5, .5), (.60, .34), (.66, .20)], (1, .86, .45), .016)
    for k in range(9): px, py = .63 + r.random() * .07, .17 + r.random() * .1; c.d.ellipse([px * c.n, py * c.n, (px + .024) * c.n, (py + .024) * c.n], fill=(255, 226, 96, 255))
    C[14] = c.fini()
    A = Image.new('RGBA', (CELL * 4, CELL * 4), (0, 0, 0, 0))
    for k, i in enumerate(C):  # marge étendue pour éviter les franges aux niveaux de mip
        a = np.asarray(i).astype('f4') / 255; m = a[..., 3] > .5; idx = ndi.distance_transform_edt(~m, return_distances=False, return_indices=True); rgb = a[..., :3][idx[0], idx[1]]; A.paste(Image.fromarray((np.dstack([rgb, a[..., 3]]) * 255).astype('u1'), 'RGBA'), ((k % 4) * CELL, (k // 4) * CELL))
    p = os.path.join(SORTIE, 'feuillage.webp'); A.save(p, quality=88, alpha_quality=92, exact=True, method=6); print('feuillage.webp', os.path.getsize(p) // 1024, 'Ko')

TOUT = dict(bruit=bruit, sol=sol, objet=objet, eau=eau, ecume=ecume, nuages=nuages, cumulus=cumulus, feuillage=feuillage)
if __name__ == '__main__':
    for k in (sys.argv[1:] or TOUT): TOUT[k]()
