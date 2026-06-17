import sys
sys.path.insert(0, 'c:/Users/hp/Desktop/hairr/backend')

import cv2
import numpy as np
from services.face_detection import FaceDetectionService
from services.hair_simulation import HairSimulationService

face_svc = FaceDetectionService()
hair_svc = HairSimulationService()

img = cv2.imread('c:/Users/hp/Desktop/hairr/test_images/test_receding_hairline.jpg')
result = face_svc.detect_landmarks(img)

if not result['face_detected']:
    print('NO FACE DETECTED')
    sys.exit(1)

landmarks = result['landmarks']
hairline = result['hairline']
h, w = img.shape[:2]

# Test full simulation
sim = hair_svc.simulate_hair(
    img, landmarks, hairline,
    density=50, hair_color='#2C1810', hairstyle='short'
)

# Metrics
scalp_mask = hair_svc._create_full_scalp_mask(img, landmarks, hairline)
hair_mask = hair_svc._build_alpha_mask(scalp_mask, h, w, 'short')
hair_region = sim[hair_mask > 0.1]

print('=== HAIR SIMULATION RESULTS ===')
print(f'Image size: {w}x{h}')
print(f'Hairline y: {hairline["y"]}')
print(f'Scalp mask pixels: {np.sum(scalp_mask > 0)} ({np.sum(scalp_mask>0)/(w*h)*100:.1f}%)')
print(f'Hair region pixels: {len(hair_region)}')
print(f'Hair region mean: {hair_region.mean():.1f}')
print(f'Top-100 rows mean: {sim[:100, :].mean():.1f}')
print(f'Overall mean: {sim.mean():.1f}')
print(f'Original mean: {img.mean():.1f}')

# Save
cv2.imwrite('c:/Users/hp/Desktop/hairr/backend/debug/final_hair.png', sim)

# Test all styles
for style in ['buzz', 'short', 'medium', 'long', 'dense']:
    s = hair_svc.simulate_hair(
        img.copy(), landmarks, hairline,
        density=50, hair_color='#3D2314', hairstyle=style
    )
    dark = np.sum(np.all(s < 80, axis=2))
    print(f'{style}: dark={dark}, mean={s.mean():.1f}')
    cv2.imwrite(f'c:/Users/hp/Desktop/hairr/backend/debug/hair_{style}.png', s)

print('SUCCESS: All images saved to backend/debug/')
