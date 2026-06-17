"""
Generate example test face images for HairArchitect AI.
Creates synthetic face images with different hairline patterns for testing.
"""
import os
import numpy as np
import cv2


def create_test_face(width=640, height=800, hairline_type="normal"):
    """Create a synthetic test face image."""
    img = np.full((height, width, 3), (210, 180, 160), dtype=np.uint8)  # Skin tone

    center_x, center_y = width // 2, height // 2

    # Draw face oval
    face_axis_x, face_axis_y = int(width * 0.30), int(height * 0.38)
    cv2.ellipse(img, (center_x, center_y), (face_axis_x, face_axis_y), 0, 0, 360, (190, 160, 140), -1)

    # Eyes
    eye_y = int(center_y - height * 0.06)
    left_eye_x = int(center_x - width * 0.12)
    right_eye_x = int(center_x + width * 0.12)
    eye_radius = int(width * 0.035)

    # Eye whites
    cv2.circle(img, (left_eye_x, eye_y), eye_radius, (240, 240, 240), -1)
    cv2.circle(img, (right_eye_x, eye_y), eye_radius, (240, 240, 240), -1)

    # Irises
    cv2.circle(img, (left_eye_x, eye_y), int(eye_radius * 0.5), (80, 60, 40), -1)
    cv2.circle(img, (right_eye_x, eye_y), int(eye_radius * 0.5), (80, 60, 40), -1)

    # Pupils
    cv2.circle(img, (left_eye_x, eye_y), int(eye_radius * 0.25), (20, 20, 20), -1)
    cv2.circle(img, (right_eye_x, eye_y), int(eye_radius * 0.25), (20, 20, 20), -1)

    # Eyebrows
    brow_y = int(eye_y - height * 0.06)
    brow_thickness = max(2, int(height * 0.008))
    cv2.line(img, (left_eye_x - 20, brow_y), (left_eye_x + 20, brow_y - 5), (60, 50, 40), brow_thickness)
    cv2.line(img, (right_eye_x - 20, brow_y - 5), (right_eye_x + 20, brow_y), (60, 50, 40), brow_thickness)

    # Nose
    nose_top = (center_x, int(eye_y + height * 0.08))
    nose_bottom = (center_x, int(eye_y + height * 0.18))
    cv2.line(img, nose_top, nose_bottom, (170, 140, 120), 2)
    # Nostrils
    cv2.ellipse(img, (center_x - 8, nose_bottom[1]), (6, 3), 0, 0, 360, (140, 110, 90), -1)
    cv2.ellipse(img, (center_x + 8, nose_bottom[1]), (6, 3), 0, 0, 360, (140, 110, 90), -1)

    # Mouth
    mouth_y = int(nose_bottom[1] + height * 0.10)
    mouth_width = int(width * 0.15)
    cv2.ellipse(img, (center_x, mouth_y), (mouth_width, 8), 0, 0, 360, (160, 80, 80), -1)
    cv2.line(img, (center_x - mouth_width + 5, mouth_y), (center_x + mouth_width - 5, mouth_y), (180, 100, 100), 1)

    # Chin
    chin_y = int(center_y + height * 0.32)
    cv2.ellipse(img, (center_x, chin_y), (int(width * 0.15), 10), 0, 0, 360, (190, 160, 140), -1)

    # Hair / Scalp area (the region above eyebrows where hair would go)
    if hairline_type == "normal":
        hair_top = int(center_y - height * 0.32)
        hair_points = np.array([
            [int(center_x - width * 0.30), int(center_y - height * 0.15)],
            [int(center_x - width * 0.20), hair_top],
            [int(center_x), hair_top - 10],
            [int(center_x + width * 0.20), hair_top],
            [int(center_x + width * 0.30), int(center_y - height * 0.15)],
            [int(center_x + width * 0.28), int(center_y - height * 0.12)],
            [int(center_x - width * 0.28), int(center_y - height * 0.12)],
        ])
        cv2.fillPoly(img, [hair_points], (50, 40, 30))
    elif hairline_type == "receding":
        # M-shaped receding hairline
        hair_top = int(center_y - height * 0.28)
        hair_points = np.array([
            [int(center_x - width * 0.30), int(center_y - height * 0.15)],
            [int(center_x - width * 0.15), hair_top],
            [int(center_x - width * 0.05), int(center_y - height * 0.22)],
            [int(center_x), hair_top - 5],
            [int(center_x + width * 0.05), int(center_y - height * 0.22)],
            [int(center_x + width * 0.15), hair_top],
            [int(center_x + width * 0.30), int(center_y - height * 0.15)],
            [int(center_x + width * 0.28), int(center_y - height * 0.12)],
            [int(center_x - width * 0.28), int(center_y - height * 0.12)],
        ])
        cv2.fillPoly(img, [hair_points], (50, 40, 30))
    elif hairline_type == "high":
        # Very high hairline (large forehead)
        hair_top = int(center_y - height * 0.38)
        hair_points = np.array([
            [int(center_x - width * 0.30), int(center_y - height * 0.20)],
            [int(center_x - width * 0.18), hair_top],
            [int(center_x), hair_top - 5],
            [int(center_x + width * 0.18), hair_top],
            [int(center_x + width * 0.30), int(center_y - height * 0.20)],
            [int(center_x + width * 0.28), int(center_y - height * 0.17)],
            [int(center_x - width * 0.28), int(center_y - height * 0.17)],
        ])
        cv2.fillPoly(img, [hair_points], (50, 40, 30))
    elif hairline_type == "side_loss":
        # Temple recession / side loss
        hair_top = int(center_y - height * 0.32)
        # Left side receded
        hair_points_left = np.array([
            [int(center_x - width * 0.30), int(center_y - height * 0.12)],
            [int(center_x - width * 0.25), int(center_y - height * 0.08)],
            [int(center_x - width * 0.15), int(center_y - height * 0.18)],
            [int(center_x - width * 0.10), hair_top],
            [int(center_x - width * 0.05), hair_top - 5],
        ])
        # Right side normal
        hair_points_right = np.array([
            [int(center_x + width * 0.05), hair_top - 5],
            [int(center_x + width * 0.15), hair_top],
            [int(center_x + width * 0.25), int(center_y - height * 0.15)],
            [int(center_x + width * 0.30), int(center_y - height * 0.12)],
            [int(center_x + width * 0.28), int(center_y - height * 0.10)],
            [int(center_x - width * 0.28), int(center_y - height * 0.10)],
        ])
        cv2.fillPoly(img, [hair_points_left], (50, 40, 30))
        cv2.fillPoly(img, [hair_points_right], (50, 40, 30))

    # Ears
    ear_y = int(center_y - height * 0.02)
    cv2.ellipse(img, (int(center_x - width * 0.30), ear_y), (8, 18), 0, 0, 360, (190, 160, 140), -1)
    cv2.ellipse(img, (int(center_x + width * 0.30), ear_y), (8, 18), 0, 0, 360, (190, 160, 140), -1)

    # Add some noise for realism
    noise = np.random.normal(0, 3, img.shape).astype(np.int16)
    img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)

    # Slight blur for photo-like quality
    img = cv2.GaussianBlur(img, (3, 3), 0.5)

    return img


def main():
    os.makedirs("test_images", exist_ok=True)

    print("Generating test face images...")

    test_cases = [
        ("test_normal.jpg", "normal", "Normal hairline with full coverage"),
        ("test_receding.jpg", "receding", "M-shaped receding hairline"),
        ("test_high.jpg", "high", "High hairline with large forehead"),
        ("test_side_loss.jpg", "side_loss", "Temple recession on left side"),
    ]

    for filename, hair_type, description in test_cases:
        img = create_test_face(640, 800, hair_type)
        filepath = os.path.join("test_images", filename)
        cv2.imwrite(filepath, img)
        print(f"  Created: {filepath} — {description}")

    print(f"\nAll test images saved to ./test_images/")
    print("Upload these to HairArchitect AI to test different hairline scenarios.")


if __name__ == "__main__":
    main()

