#Вероятностная
imPH = Image.new('RGB',(1000,1000),'white')
draw = ImageDraw.Draw(imPH)


prev = 0
c = round(MIN_X,2)+1
for x,y in d.items():
    x1 = prev+1
    y1 = 500-(round(y/n,3)*1000)
    x2 = x1 + 40
    y2 = 500
    draw.rectangle((x1,y1,x2,y2),fill='blue')
    if y1 != y2:
        draw.rectangle((x1-1,y1-1,x2-1,y2-1),outline=(0,255,255))
        draw.text((x1 + 5, y2 + 2), f"{round(y/n,3)}",fill='blue')
    draw.line((x2, y2, x2, y2 + 15), fill='black', width=1)
    draw.text((x2,y2+15),f"{x}",fill='black')
    prev = x2
draw.line((1,0,1,500),fill='black',width=1)
draw.line((1,500,201,500),fill='black',width=1)
imPH.save('PH.jpg', quality=95)



#Частотная
imFH = Image.new('RGB',(500,500),'white')
draw = ImageDraw.Draw(imFH)

prev = 0
for x,y in d.items():
    x1 = prev + 1
    y1 = 200-y
    x2 = x1 + 40
    y2 = 200
    draw.rectangle((x1, y1, x2, y2), fill='blue')
    if y1 != y2:
        draw.rectangle((x1-1,y1-1,x2-1,y2-1),outline=(0,255,255))
        draw.text((x1 + 15, y2 + 2), f"{y}",fill='blue')
    draw.line((x2,y2,x2,y2+15),fill='black',width=1)
    draw.text((x2, y2 + 15), f"{x}", fill='black')
    prev = x2

imFH.save('FH.jpg',quality=95)

#Эмпирическая
imEH = Image.new('RGB',(1500,1500),'white')
draw = ImageDraw.Draw(imEH)
EMP_X = []

for i in range(n):
    EMP_X.append(round(i/n,2))

for _ in range(n):
    for i in range(1,n):
        if LIST_X[i] == LIST_X[i-1]:
            EMP_X[i-1] = EMP_X[i]

prevx = 100
prevy = 200
for i in range(n):
    x1 = prevx
    y1 = prevy
    x2 = LIST_X[i]*10
    y2 = 1300-EMP_X[i]*1000
    draw.line((x1-990,y1,x1-990,y2),fill='black',width=1)
    draw.line((x1-990,1300,x1-990,1303),fill='black',width=1)
    draw.line((x1-990,y2,x2-990,y2),fill='black',width=1)
    prevy = y2
    prevx = x2


print(LIST_X)
print(EMP_X)
print(d)
for i in range(200,1200,200):
    for j in range(101,1300,2):
        draw.point((j,1300-i),fill='gray')
    draw.text((100-20,1300-i),f"{round(i/1000,1)}",fill='black')

draw.line((MEDIANA*10-990,0,MEDIANA*10-990,1300),fill='red',width=1)
draw.line((100,800,1300,800),fill='blue',width=1)
draw.line((100,0,100,1300),fill='black',width=1)
draw.line((100,1300,1300,1300),fill='black',width=1)
imEH.save('EH.jpg',quality=95)



#Распределение данных
imRD = Image.new('RGB',(1500,1500),'white')
draw = ImageDraw.Draw(imRD)
prevx = 1
prevy = LIST_X[0]
for i in range(1,n):
    draw.line((prevx,1300-prevy*10,prevx+10,1300-LIST_X[i]*10),fill='black')
    prevy = LIST_X[i]
    prevx += 10

draw.line((1,0,1,1300),fill='black',width=1)
draw.line((1,1300,1300,1300),fill='black',width=1)
imRD.save('RD.jpg',quality=95)
