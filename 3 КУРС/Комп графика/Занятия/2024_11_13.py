import matplotlib.pyplot as plt
import numpy as np

a = 1024
b = 1024
r = 200
img = np.zeros((a, b, 3), dtype = np.uint8) # создание пустого черногоизображения

# for x in range(0,a):
#     for y in range(0,b):
#         if ((x-a/2)**2 + (y-b/2)**2<r**2):
#             img[x, y, 0] = 255 
#         if ((x-a/2)**2 + (y-b/2)**2<(r/2)**2):
#             img[x, y, 1] = 255 
#         if ((x-a/2)**2 + (y-b/2)**2<(r/4)**2):
#             img[x, y, 2] = 255 

for i in range(360):
    cs = np.cos(i)
    sn = np.sin(i)
    img[round(r*cs)+512,512:round(r*sn)+512, 0] = 255 
    img[round(r*cs)+512,round(r*sn)+512:512, 0] = 255
    
    img[round(r/2*cs)+512,512:round(r/2*sn)+512, 1] = 255 
    img[round(r/2*cs)+512,round(r/2*sn)+512:512, 1] = 255 

    img[round(r/4*cs)+512,512:round(r/4*sn)+512, 2] = 255 
    img[round(r/4*cs)+512,round(r/4*sn)+512:512, 2] = 255  






plt.figure() # создание графического окна
plt.imshow(img) # отображение изображение
plt.show() # отображение на экране