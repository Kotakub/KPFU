text = ('приветы мистер андрей андрей \nандрей')
abzazes = text.split('\n')

inp = input()

words = inp.lower().split(' ')
i = 1
wordAll = {}
wordAll[inp] = 0
for abzaz in abzazes:
    print(f'Абзац №{i}:')
    i+=1
    used = []
    k = abzaz.lower().count(inp)
    print(f'{inp}: {k}')
    wordAll[inp] += k
    for word in words:
        if word not in used:
            k = abzaz.lower().count(word)
            print(f'{word}: {k}')
            used.append(word)
            if word in wordAll:
                wordAll[word] += k
            else:
                wordAll[word] = k
print('Во всём тексте')
for key,value in wordAll.items():
    print(f'{key}: {value}')