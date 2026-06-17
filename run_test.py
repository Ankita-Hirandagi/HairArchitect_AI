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

if not result['face_detected']:
    print('NO FACE'); sys.exit(1)

sim = hair.simulate_hair(
    img, result['landmarks'], result['hairline'],
    density=50, hair_color='#2C1810', hairstyle='short'
)

tex = cv2.imread('backend/debug/02_hair_texture.png')
print('Image:', img.shape)
print('Hair texture mean:', tex.mean())
print('Hair texture max:', tex.max())
print('Final mean:', sim.mean())
print('Final min:', sim.min(), 'max:', sim.max())
print('Top 100 rows mean:', sim[:100,:].mean())
cv2.imwrite('backend/debug/final_test.png', sim)
print('SUCCESS')
