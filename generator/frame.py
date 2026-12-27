
import json
m=json.load(open('maze.json'));g=[list(r) for r in m['maze']]
for k,c in(('G2','S'),('G1','C'),('P','m')): g[m[k][0]][m[k][1]]=c
t='\x1b[2J\x1b[H\n\nC R U M B T R A I L\n\nm you, eating every crumb .\nC cat, follows your scent trail\nS shadow, copies your every step\nwasd or arrows move, q quits\n00 of 60 crumbs\n\n'+'\n'.join(''.join(r) for r in g)
open('frame.txt','w').write(t)
