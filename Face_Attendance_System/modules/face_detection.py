import cv2
cascade=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
def faces(frame):
    gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
    return [cv2.resize(gray[y:y+h,x:x+w],(160,160)) for x,y,w,h in cascade.detectMultiScale(gray,1.2,5,minSize=(70,70))]
