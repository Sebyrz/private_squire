# Primer plano del búho con ojos de anillos y párpados a media asta, para el meme "is listening".
import math
S = 2
W, H = 48*S, 30*S
COL = {'K':'#050A07','G':'#1F5C36','g':'#123B22','L':'#2E7A48','O':'#36E0E8','o':'#1C9AA3',
       'Y':'#F2C14E','y':'#9A6416','r':'#B3261E','p':'#1A0E05','W':'#FFF4D6'}
g = [['.'] * W for _ in range(H)]
def p(x, y, c):
    if 0 <= x < W and 0 <= y < H: g[y][x] = c

# cabeza ancha que llena el cuadro, con penachos rojos
for y in range(H):
    for x in range(W):
        dx = (x/S - 23.5) / 25; dy = (y/S - 17) / 16
        if dx*dx + dy*dy <= 1: p(x, y, 'G')
for lado in (0, 1):
    for i in range(6*S):
        for j in range(6*S - i):
            x = 4*S + j + i if lado == 0 else W - 1 - 4*S - j - i
            p(x, 6*S - i, 'r' if i > 3*S else 'g')
# disco facial
for cx in (14.5, 32.5):
    for y in range(H):
        for x in range(W):
            if math.hypot(x/S - cx, (y/S - 16) * 1.05) <= 11: p(x, y, 'L')
# ojos de anillos
anillos = [(8.6, 'K'), (8.0, 'Y'), (6.8, 'y'), (6.1, 'Y'), (4.9, 'y'), (4.2, 'Y'), (3.0, 'y'), (2.3, 'Y'), (1.3, 'p')]
for cx in (14.5, 32.5):
    for y in range(H):
        for x in range(W):
            d = math.hypot(x/S + .25 - cx, y/S + .25 - 15.5)
            for r, c in anillos:
                if d <= r: color = c
            if d <= 8.6: p(x, y, color)
    # párpado a media asta: tapa el tercio de arriba
    for y in range(6*S, 12*S):
        for x in range(W):
            if math.hypot(x/S + .25 - cx, y/S + .25 - 15.5) <= 8.6:
                p(x, y, 'K' if y >= 12*S - S else 'G')
    for x in range(int((cx-3)*S), int((cx-3)*S) + S):
        for y in range(13*S, 13*S + S): p(x, y, 'W')  # brillo chico
# pico
for y in range(20*S, 24*S):
    for x in range(23*S, 25*S): p(x, y, 'O' if y < 23*S else 'o')
# contorno
llenos = [(x, y) for y in range(H) for x in range(W) if g[y][x] != '.']
for (x, y) in llenos:
    for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
        nx, ny = x+dx, y+dy
        if 0 <= nx < W and 0 <= ny < H and g[ny][nx] == '.': g[ny][nx] = 'K'
rects = ''.join(f'<rect x="{x}" y="{y}" width="1.02" height="1.02" fill="{COL[c]}"/>'
                for y, row in enumerate(g) for x, c in enumerate(row) if c != '.')
open('buho-mirada.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" shape-rendering="crispEdges">{rects}</svg>')
