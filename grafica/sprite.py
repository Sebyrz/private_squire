# Escudero 8 bits original para private_squire: armadura verde, detalles naranjos.
W, H = 28, 28
g = [['.'] * W for _ in range(H)]
def p(x, y, c):
    if 0 <= x < W and 0 <= y < H: g[y][x] = c
def rect(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): p(x, y, c)
D = 2  # corre cuerpo y pergamino para darle aire al escudo

# penacho
for x, y in [(12,0),(13,0),(14,0),(11,1),(12,1),(13,1),(14,1),(12,2),(13,2),(14,2)]: p(x+D, y, 'R')
# casco
rect(9+D,3,16+D,10,'K'); rect(10+D,4,15+D,9,'S'); rect(15+D,4,15+D,9,'s'); p(11+D,5,'W')
rect(10+D,7,15+D,7,'K'); p(12+D,4,'G'); p(13+D,4,'G')      # visera + filo naranjo
for x in (11,13): p(x+D,8,'K')
# cuello y torso
rect(10+D,11,15+D,11,'K'); rect(11+D,11,14+D,11,'s')
rect(9+D,12,16+D,19,'K'); rect(10+D,12,15+D,18,'S'); rect(15+D,12,15+D,18,'s'); p(11+D,13,'W')
rect(12+D,14,13+D,15,'G')                                    # emblema en el pecho
rect(10+D,18,15+D,18,'R'); p(12+D,18,'G'); p(13+D,18,'G')    # cinturón naranjo
# piernas y botas
rect(10+D,19,12+D,25,'K'); rect(11+D,19,11+D,24,'S')
rect(13+D,19,15+D,25,'K'); rect(14+D,19,14+D,24,'s')
rect(9+D,25,12+D,26,'K'); rect(13+D,25,16+D,26,'K'); rect(10+D,25,11+D,25,'R'); rect(14+D,25,15+D,25,'R')
# escudo con onda de audio
rect(0,11,10,20,'K'); rect(1,12,9,19,'G'); rect(2,13,8,19,'R')
rect(1,21,9,21,'K'); rect(2,20,8,20,'G'); rect(3,20,7,20,'R'); rect(2,21,8,21,'K'); rect(3,21,7,21,'G')
rect(3,22,7,22,'K'); rect(4,22,6,22,'G'); rect(4,23,6,23,'K')
p(0,20,'.'); p(10,20,'.'); p(1,20,'K'); p(9,20,'K'); p(0,21,'.'); p(10,21,'.'); p(1,21,'.'); p(9,21,'.'); p(2,22,'.'); p(8,22,'.')
for x, (a, b) in [(3,(15,17)), (5,(13,19)), (7,(14,18))]:
    rect(x, a, x, b, 'W')
# pergamino con la transcripción
rect(17+D,12,24+D,22,'K'); rect(18+D,13,23+D,21,'P')
rect(17+D,11,24+D,12,'K'); rect(18+D,11,23+D,11,'B')
rect(17+D,22,24+D,23,'K'); rect(18+D,23,23+D,23,'B')
for y, largo in [(14,5),(16,4),(18,5),(20,3)]: rect(19+D,y,18+D+largo,y,'k')
p(16+D,15,'K'); p(17+D,15,'s'); p(16+D,16,'K'); p(17+D,16,'s')

COL = {'K':'#070B08','S':'#5DBB4C','s':'#2E7D3A','W':'#F4FFE8','R':'#FF6A13',
       'G':'#FFAA2B','B':'#7A4524','P':'#F6EEDD','k':'#9C8F7A'}
rects = ''.join(f'<rect x="{x}" y="{y}" width="1.02" height="1.02" fill="{COL[c]}"/>'
                for y,row in enumerate(g) for x,c in enumerate(row) if c != '.')
open('squire.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" shape-rendering="crispEdges">{rects}</svg>')
