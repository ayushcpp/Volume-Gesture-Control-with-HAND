import math
import time
from ctypes import cast, POINTER

import cv2
import numpy as np
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

from HAND_TRACKING import HandTrackingModule as htm

########################
wCam, hCam = 680, 420
########################


cap = cv2.VideoCapture(0)
cap.set(3, wCam)
cap.set(4, hCam)
pTime = 0
detector = htm.handDetector(detectionConf=0.5)
volume = 0
vol = 0
volBar = 400
volPer = 0
devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(
    IAudioEndpointVolume._iid_, CLSCTX_ALL, None
)
volume = cast(interface, POINTER(IAudioEndpointVolume))
volRange = volume.GetVolumeRange()

minVOl = volRange[0]
maxVOL = volRange[1]
while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)
    img,results = detector.findHands(img)
    lmlist = detector.find_position(img, draw=False)# New List in each Frame
    if len(lmlist) != 0:
        x1, y1 = lmlist[4][1], lmlist[4][2]
        x2, y2 = lmlist[8][1], lmlist[8][2]
        cv2.circle(
            img,
            (x1, y1),
            15,
            (255, 0, 255),
            cv2.FILLED
        )
        cv2.circle(
            img,
            (x2, y2),
            15,
            (255, 0, 255),
            cv2.FILLED
        )
        cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 3)
        cx, cy = int((x1 + x2) / 2), int((y1 + y2) / 2)
        cv2.circle(img, (cx, cy), 10, (0, 255, 0), cv2.FILLED)
        length = math.hypot(x2 - x1, y2 - y1)
        # print(length)
        # Hand Range: 10 to 170
        # Volume Range:-96 to 0
        vol = np.interp(length, [10, 170], [minVOl, maxVOL])
        volBar = np.interp(length, [10, 170], [400, 150])
        volPer = np.interp(length, [10, 170], [0, 100])
        # print(int(length),vol)
        volume.SetMasterVolumeLevel(vol, None)
        if length < 30:
            cv2.circle(img,
                       (cx, cy)
                       , 10,
                       (255, 0, 0),
                       cv2.FILLED)
    cv2.rectangle(img, (50, 150), (95, 400), (0, 255, 0), 2)
    cv2.rectangle(img, (50, int(volBar)), (95, 400), (0, 255, 0), cv2.FILLED)
    cv2.putText(img, f"VOL :{int(volPer)}%", (40, 140), cv2.FONT_HERSHEY_COMPLEX, 1, (0, 0, 255), 2)
    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime = cTime

    cv2.putText(img, f"FPS:{int(fps)}", (40, 70), cv2.FONT_HERSHEY_COMPLEX, 3, (255, 0, 0), 3)

    cv2.imshow("Image", img)
    if cv2.waitKey(1) & 0xFF == 27:
        break
cap.release()
cv2.destroyAllWindows()
