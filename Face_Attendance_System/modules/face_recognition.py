import cv2,numpy as np
from database import ROOT

def train():
    images=[]; labels=[]
    for folder in (ROOT/'dataset').glob('student_*'):
        for path in folder.glob('*.png'):
            im=cv2.imread(str(path),0)
            if im is not None:
                images.append(im); labels.append(int(folder.name.split('_')[1]))
    if not images: raise ValueError('Capture student faces first.')
    model=cv2.face.LBPHFaceRecognizer_create(); model.train(images,np.array(labels,dtype=np.int32)); model.write(str(ROOT/'models/face_model.yml'))

def recognize(face):
    model=cv2.face.LBPHFaceRecognizer_create(); model.read(str(ROOT/'models/face_model.yml'))
    label,distance=model.predict(face)
    return label if distance<55 else None
