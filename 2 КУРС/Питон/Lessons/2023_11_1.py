#1
def sort_key(e):
    return e[1]

d = {'m':100,'a':70,'k':110}
p = sorted(d.items(),key = sort_key)
print([c[0] for c in p])

#2
s = 'CaAbAcDdC'
g = {}
for c in s:
    g[c] = g.get(c,0) + 1
print(g)
