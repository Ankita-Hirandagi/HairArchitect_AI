import sys
sys.path.insert(0, 'backend')
import cv2
import numpy as np
from services.face_detection import FaceDetectionService
from services.hair_simulation import HairSimulationService

face = FaceDetectionService()
hair = HairSimulationService()

img = cv2.imread('test_images/test_receding_hairline.jpg')
result = face.detect_landmarks(img)

landmarks = result['landmarks']
print('Available landmark indices:', len(landmarks))
for i in [10, 127, 162, 21, 54, 103, 67, 109, 338, 356, 389, 251, 284, 323, 361, 454, 152]:
    if i < len(landmarks):
        print('%d: (%.0f, %.0f)' % (i, landmarks[i]['x'], landmarks[i]['y']))

mask = hair._create_scalp_mask(img, landmarks, result['hairline'])
print('Mask coverage:', np.sum(mask > 0), 'pixels')
cv2.imwrite('backend/debug/current_mask.png', mask)

texture = hair._load_hair_texture(img.shape[0], img.shape[1], 'short', '#2C1810', 50)
print('Texture shape:', texture.shape)
cv2.imwrite('backend/debug/current_texture.png', texture)
print('Done')
