# Python program to open the
# camera in Tkinter
# Import the libraries,
# tkinter, cv2, Image and ImageTk

from tkinter import *
import cv2
from PIL import Image, ImageTk
from time import sleep
vid = cv2.VideoCapture(0)

width, height = 1280/2, 720/2

vid.set(cv2.CAP_PROP_FRAME_WIDTH, width)
vid.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

app = Tk()
app.geometry('1280x720')


app.bind('<Escape>', lambda e: app.quit())

label_widget = Label(app)
label_widget.pack()

def open_camera():
	_, frame = vid.read()

	opencv_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGBA)

	captured_image = Image.fromarray(opencv_image)

	photo_image = ImageTk.PhotoImage(image=captured_image)

	label_widget.photo_image = photo_image

	label_widget.configure(image=photo_image)

	label_widget.after(10, open_camera)
def take_photos():
	k = 1
	while k < 6:
		ret, frame = vid.read()
		cv2.imwrite(f"photo{k}.png",frame)
		sleep(5)
		k+=1





button1 = Button(app, text="Open Camera", command=open_camera)
button1.pack()
button2 = Button(app, text="Take photos", command=take_photos)
button2.pack()
app.mainloop()
