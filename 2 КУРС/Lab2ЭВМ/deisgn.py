from tkinter import *
import cv2
from PIL import Image,ImageTk
def btn_Start():
    cap = cv2.VideoCapture(0)
    while True:
        ret, frame = cap.read()
        cv2.imshow("frame", frame)
        if cv2.waitKey(10) == 27:
            break
    cap.release()

def btn_Close():
    cv2.destroyAllWindows()


root = Tk()

root.geometry('1280x720')
def aa():
    print("pizdec")
canvas = Canvas(root,height=1280,width=720)
canvas.pack()

frame = Frame(root)
frame.place(relwidth=1,relheight=1)



btnStart = Button(frame,text='Начать',bg='blue',command=btn_Start)
btnStart.pack()

btnClose = Button(frame,text='Закончить',bg='blue',command=btn_Close())
btnClose.pack()




root.mainloop()