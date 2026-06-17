import sys
sys.path.insert(0, 'backend')
import cv2
import numpy as np
from services.face_detection import FaceDetectionService
from services.hair_simulation import HairSimulationService

face_svc = FaceDetectionService()
hair_svc = HairSimulationService()

img = cv2.imread('test_images/test_receding_hairline.jpg')
h, w = img.shape[:2]
result = face_svc.detect_landmarks(img)
landmarks = result['landmarks']
hairline = result['hairline']

mask = hair_svc._create_full_scalp_mask(img, landmarks, hairline)
print(f'Image: {w}x{h} = {w*h} pixels')
print(f'Mask pixels: {np.sum(mask > 0)} ({np.sum(mask>0)/(w*h)*100:.2f}%)')
y_coords = np.where(mask > 0)[0]
x_coords = np.where(mask > 0)[1]
print(f'Mask y-range: {y_coords.min()}-{y_coords.max()} (img h={h})')
print(f'Mask x-range: {x_coords.min()}-{x_coords.max()} (img w={w})')

# Save mask overlay
overlay = img.copy()
overlay[mask > 0] = overlay[mask > 0] * 0.5 + np.array([0, 0, 200]) * 0.5
cv2.imwrite('backend/debug/mask_overlay.png', overlay)
print('Saved mask_overlay.png')
