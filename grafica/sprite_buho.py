# Búho 8 bits original para private_squire. Verde con detalles naranjos. Genera buho.svg.
W, H = 28, 29
g = [['.'] * W for _ in range(H)]
def p(x, y, c):
    if 0 <= x < W and 0 <= y < H: g[y][x] = c
def rect(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): p(x, y, c)
def esp(x, y, c): p(x, y, c); p(W - 1 - x, y, c)
def erect(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): esp(x, y, c)

Y = 1
# penachos con punta naranja
esp(5,Y+0,'O'); erect(5,Y+1,6,Y+1,'g'); erect(5,Y+2,7,Y+2,'g'); erect(6,Y+3,8,Y+3,'G')
# cabeza
rect(9,Y+3,18,Y+3,'G'); rect(6,Y+4,21,Y+13,'G'); erect(5,Y+5,5,Y+12,'G')
# disco facial y ojos grandes
erect(7,Y+5,12,Y+12,'L')
erect(8,Y+6,11,Y+10,'A'); esp(8,Y+6,'L'); esp(11,Y+6,'L'); esp(8,Y+10,'L'); esp(11,Y+10,'L')
erect(9,Y+7,10,Y+9,'K'); esp(9,Y+7,'W')
# pico
erect(13,Y+10,13,Y+11,'O'); erect(13,Y+12,13,Y+12,'o')
# cuerpo, alas y guata
rect(6,Y+14,21,Y+23,'G'); erect(5,Y+15,5,Y+22,'G')
erect(5,Y+15,7,Y+22,'g'); erect(6,Y+14,7,Y+14,'g')
for yy in (Y+17, Y+20): esp(6,yy,'G')
rect(9,Y+15,18,Y+23,'C'); erect(8,Y+16,8,Y+22,'C')
for cx, cy in [(10,Y+17),(15,Y+17),(12,Y+20),(10,Y+23-0),(15,Y+23-0)]:
    p(cx,cy,'c'); p(cx+1,cy+1,'c') if cy+1 <= Y+22 else None; p(cx+2,cy,'c')
# rama y patas
rect(0,Y+25,27,Y+26,'B'); rect(0,Y+26,27,Y+26,'b'); 
for x in (10,12): esp(x,Y+24,'O'); esp(x,Y+25,'O')
esp(11,Y+25,'O')

# contorno automático
llenos = [(x, y) for y in range(H) for x in range(W) if g[y][x] != '.']
for (x, y) in llenos:
    for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
        nx, ny = x+dx, y+dy
        if 0 <= nx < W and 0 <= ny < H and g[ny][nx] == '.': g[ny][nx] = 'K'

COL = {'K':'#050A07','G':'#1F5C36','g':'#123B22','L':'#2E7A48','C':'#CFE3D3','c':'#8FB39A',
       'A':'#36E0E8','W':'#FFFFFF','O':'#36E0E8','o':'#1C9AA3','B':'#5A3A22','b':'#3A2414'}
rects = ''.join(f'<rect x="{x}" y="{y}" width="1.02" height="1.02" fill="{COL[c]}"/>'
                for y,row in enumerate(g) for x,c in enumerate(row) if c != '.')
open('buho.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" shape-rendering="crispEdges">{rects}</svg>')
