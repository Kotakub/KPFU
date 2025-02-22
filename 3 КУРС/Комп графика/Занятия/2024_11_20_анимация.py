import numpy as np 
import matplotlib.pyplot as plt 
import matplotlib.animation as animation 
from matplotlib.animation import PillowWriter 
plt.rcParams['animation.ffmpeg_path'] = 'ffmpeg.exe' 
 
 
def shiftMatr(vec): 
    mtr = np.array([[1, 0, vec[0]], [0, 1, vec[1]], [0, 0, 1]]) 
    return mtr 
 
def rotMatr(ang): 
    mtr = np.array([[np.cos(ang), -np.sin(ang), 0], [np.sin(ang), np.cos(ang), 0], [0, 0, 1]]) 
    return mtr 
 
def to_proj_coords(x): 
    r,c = x.shape 
    x = np.concatenate([x, np.ones((1,c))], axis = 0) 
    return x 
 
def to_cart_coords(x): 
    x = x[:-1]/x[-1] 
    return x 
 
ptc0 = [100,50]
ptc1 = [100,150]

pt0 = [50, 50] 
pt1 = [50, 150]
pt2 = [150, 50]
pt3 = [150, 150]
pt4 = [50,50]
pt5 = [150,50]
pt6 = [50,150]
pt7 =  [150,150]
 
x = np.array([pt0, pt1], dtype = np.float32).T 
y = np.array([pt2, pt3], dtype = np.float32).T
z = np.array([pt4, pt5], dtype = np.float32).T
k = np.array([pt6, pt7], dtype = np.float32).T

cen = np.array([ptc0, ptc1], dtype = np.float32).T
center = np.sum(cen, axis=1)/2


x_proj = to_proj_coords(x) 
y_proj = to_proj_coords(y)
z_proj = to_proj_coords(z)
k_proj = to_proj_coords(k)

N = 200 # frames count 
size = 256 
color = np.array([0,255,0], dtype=np.uint8) 
 
frames = [] 
fig = plt.figure() 
 
for i in range(N): 
# get coords of transformed line 
    ang = i*35*np.pi/N 
    T = shiftMatr(-center)

    R = rotMatr(ang) 
    x_proj_new = np.linalg.inv(T) @ R @ T @ x_proj
    y_proj_new = np.linalg.inv(T) @ R @ T @ y_proj
    z_proj_new = np.linalg.inv(T) @ R @ T @ z_proj
    k_proj_new = np.linalg.inv(T) @ R @ T @ k_proj

    x_new = to_cart_coords(x_proj_new)
    y_new = to_cart_coords(y_proj_new)
    z_new = to_cart_coords(z_proj_new)
    k_new = to_cart_coords(k_proj_new)

    # draw line 
    img = np.zeros((size, size, 3), dtype=np.uint8) 
    line_points_count = np.int32(np.max(np.abs(x_new[:,0] - x[:,1])) + 1)
    line_points_count_y = np.int32(np.max(np.abs(y_new[:,0] - y[:,1])) + 1)
    line_points_count_z = np.int32(np.max(np.abs(z_new[:,0] - z[:,1])) + 1)
    line_points_count_k = np.int32(np.max(np.abs(k_new[:,0] - k[:,1])) + 1)
        
    t = np.linspace(0,1,line_points_count)
    tt = np.linspace(0,1,line_points_count_y)
    ttt = np.linspace(0,1,line_points_count_z)
    tttt = np.linspace(0,1,line_points_count_k)

    a = x_new[:, 0].reshape(-1, 1) 
    b = x_new[:, 1].reshape(-1, 1) 

    aa = y_new[:, 0].reshape(-1, 1)     
    bb = y_new[:, 1].reshape(-1, 1)

    aaa = z_new[:, 0].reshape(-1, 1)     
    bbb = z_new[:, 1].reshape(-1, 1) 

    aaaa = k_new[:, 0].reshape(-1, 1)     
    bbbb = k_new[:, 1].reshape(-1, 1)  

    t = t.reshape(1, -1) 
    line_points = (1 - t) * a + t * b # not clean lines, use Bresehnam instead 
    line_points = np.int32(np.round(line_points)) 

    line_points_y = (1 - t) * aa + t * bb # not clean lines, use Bresehnam instead 
    line_points_y = np.int32(np.round(line_points_y)) 

    line_points_z = (1 - t) * aaa + t * bbb # not clean lines, use Bresehnam instead 
    line_points_z = np.int32(np.round(line_points_z)) 

    line_points_k = (1 - t) * aaaa + t * bbbb # not clean lines, use Bresehnam instead 
    line_points_k = np.int32(np.round(line_points_k)) 

    img[line_points[0], line_points[1],0] = 255 #верх
    img[line_points_y[0], line_points_y[1],1] = 255 #низ
    img[line_points_z[0], line_points_z[1],2] = 255 #лево
    img[line_points_k[0], line_points_k[1]] = 255 #право

    


    print(line_points[0],line_points_y[0])
    im = plt.imshow(img) 
    frames.append([im]) 
 
 
print('Frames creation finshed.') 
 
 
#mp4 animation creation 
# ani = animation.ArtistAnimation(fig, frames, interval=40, blit=True, repeat_delay=0) 
# Writer = animation.writers['ffmpeg'] 
# writer = Writer(fps=24, metadata=dict(artist='Me'), bitrate=1800) 
# ani.save('line.mp4', writer) 
# ani.save('simple_animation.mp4') 
 
 
# gif animation creation 
ani = animation.ArtistAnimation(fig, frames, interval=1, blit=True, repeat_delay=0) 
writer = PillowWriter(fps=24) 
ani.save("line.gif", writer=writer) 
 

plt.show()