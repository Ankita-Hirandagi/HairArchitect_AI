import os

content = r'''import cv2
import numpy as np
from typing import Dict, List, Tuple
import logging
import os

logger = logging.getLogger(__name__)

HAIR_ASSETS_DIR = os.path.join(os.path.dirname(__file__), '..', 'assets', 'hair_textures')


class HairSimulationService:
    """
    Realistic hair transplant simulation using multi-layer procedural strand
    rendering with physics-based curves, clumping, and natural lighting.
    """

    # ------------------------------------------------------------------
    # PUBLIC API
    # ------------------------------------------------------------------

    def simulate_hair(self, image, landmarks, hairline, density=45.0,
                      hairline_adjustment=0.0, hair_color='#2C1810',
                      hairstyle='short'):
        h, w = image.shape[:2]
        adjusted = self._adjust_hairline(hairline, hairline_adjustment, h, w)
        scalp_mask = self._create_scalp_mask(landmarks, adjusted, h, w)
        alpha_mask = self._build_alpha_mask(scalp_mask, landmarks, h, w, hairstyle)
        color_bgr = self._hex_to_bgr(hair_color)

        # Generate realistic multi-layer hair
        hair_mass = self._generate_hair_texture(
            h, w, landmarks, adjusted, color_bgr, density, hairstyle, alpha_mask)

        # Composite with advanced blending
        result = self._composite_hair(image, hair_mass, alpha_mask)
        result = self._add_scalp_shadow(result, image, alpha_mask, landmarks)
        result = self._match_lighting(result, image, alpha_mask)
        result = self._add_hairline_detail(result, landmarks, adjusted, color_bgr, density)
        result = self._add_baby_hairs(result, landmarks, adjusted, color_bgr, density)
        return result

    def create_scalp_mask(self, image, landmarks):
        h, w = image.shape[:2]
        default = {'y': h * 0.25, 'points': []}
        mask = self._create_scalp_mask(landmarks, default, h, w)
        overlay = image.copy()
        colored = np.zeros_like(image)
        colored[mask > 0.1] = [0, 140, 255]
        overlay = cv2.addWeighted(overlay, 1.0, colored, 0.3, 0)
        edges = cv2.Canny((mask * 255).astype(np.uint8), 50, 150)
        overlay[edges > 0] = [0, 200, 255]
        return overlay

    def get_hair_mask_only(self, image, landmarks, hairline, hairline_adjustment=0.0):
        h, w = image.shape[:2]
        adjusted = self._adjust_hairline(hairline, hairline_adjustment, h, w)
        mask = self._create_scalp_mask(landmarks, adjusted, h, w)
        vis = np.zeros_like(image)
        vis[:, :, 0] = (mask * 180).astype(np.uint8)
        vis[:, :, 1] = (mask * 120).astype(np.uint8)
        vis[:, :, 2] = (mask * 60).astype(np.uint8)
        return vis

    # ------------------------------------------------------------------
    # REALISTIC HAIR GENERATION
    # ------------------------------------------------------------------

    def _generate_hair_texture(self, h, w, landmarks, hairline, color_bgr,
                               density, hairstyle, alpha_mask):
        """
        Generate realistic hair using multi-layer procedural strand renderer.
        Layers: shadow volume -> base strands -> highlights -> flyaways.
        """
        # Try texture base layer
        texture = self._load_texture_asset(hairstyle, color_bgr)
        if texture is not None:
            texture = self._recolor_texture(texture, color_bgr)
            dst_quad = self._compute_dst_quad(landmarks, hairline, h, w)
            base_layer = self._warp_texture(texture, dst_quad, h, w)
        else:
            base_layer = None

        # Generate procedural multi-layer hair
        hair_rgba = self._generate_procedural_hair(
            h, w, landmarks, hairline, color_bgr, density, hairstyle, alpha_mask)

        # Blend texture base with procedural detail
        if base_layer is not None:
            hair_rgba = self._blend_hair_layers(base_layer, hair_rgba)

        return hair_rgba

    def _generate_procedural_hair(self, h, w, landmarks, hairline, color_bgr,
                                  density, hairstyle, alpha_mask):
        """
        Four-pass realistic strand renderer.
        """
        configs = {
            'buzz':    {'count': 6000,  'min_len': 3,  'max_len': 18, 'blur': 1,
                        'curl': 0.0,  'clump_size': 4,   'thick_root': 2, 'thick_tip': 1, 'gravity': 0.0},
            'short':   {'count': 10000, 'min_len': 8,  'max_len': 40, 'blur': 1,
                        'curl': 0.03, 'clump_size': 8,   'thick_root': 3, 'thick_tip': 1, 'gravity': 0.05},
            'medium':  {'count': 13000, 'min_len': 15, 'max_len': 80, 'blur': 2,
                        'curl': 0.06, 'clump_size': 12,  'thick_root': 3, 'thick_tip': 1, 'gravity': 0.12},
            'long':    {'count': 16000, 'min_len': 25, 'max_len': 160, 'blur': 2,
                        'curl': 0.10, 'clump_size': 15,  'thick_root': 4, 'thick_tip': 1, 'gravity': 0.22},
            'fade':    {'count': 9000,  'min_len': 5,  'max_len': 32, 'blur': 1,
                        'curl': 0.02, 'clump_size': 6,   'thick_root': 2, 'thick_tip': 1, 'gravity': 0.04},
            'transplant': {'count': 11000, 'min_len': 10, 'max_len': 50, 'blur': 1,
                           'curl': 0.04, 'clump_size': 9,   'thick_root': 3, 'thick_tip': 1, 'gravity': 0.07},
            'dense':   {'count': 18000, 'min_len': 12, 'max_len': 70, 'blur': 2,
                        'curl': 0.05, 'clump_size': 14,  'thick_root': 4, 'thick_tip': 1, 'gravity': 0.10},
            'receding':{'count': 8000,  'min_len': 6,  'max_len': 35, 'blur': 1,
                        'curl': 0.03, 'clump_size': 7,   'thick_root': 2, 'thick_tip': 1, 'gravity': 0.05},
        }
        cfg = configs.get(hairstyle, configs['short'])
        count = int(cfg['count'] * density / 45.0)

        # Face geometry
        try:
            cx = int((landmarks[127]['x'] + landmarks[356]['x']) / 2)
            hy = int(hairline.get('y', h * 0.25))
            brow_y = int(min(landmarks[70]['y'], landmarks[300]['y']))
            left_temple_x = int(landmarks[127]['x'])
            right_temple_x = int(landmarks[356]['x'])
        except Exception:
            cx = w // 2
            hy = int(h * 0.25)
            brow_y = int(h * 0.45)
            left_temple_x = int(w * 0.15)
            right_temple_x = int(w * 0.85)

        mask_u8 = (alpha_mask * 255).astype(np.uint8)

        # Layer 1: Shadow volume
        shadow_canvas = np.zeros((h, w, 4), dtype=np.uint8)
        shadow_count = int(count * 0.6)
        shadow_color = tuple(max(0, c - 35) for c in color_bgr)
        np.random.seed(42)
        for _ in range(shadow_count):
            strand = self._sample_strand(
                h, w, cx, hy, brow_y, left_temple_x, right_temple_x,
                cfg, hairstyle, mask_u8, shadow=True
            )
            if strand is None:
                continue
            self._draw_bezier_strand(
                shadow_canvas, strand['points'], strand['thicknesses'],
                shadow_color, shadow=True
            )
        if cfg['blur'] > 0:
            k = cfg['blur'] * 2 + 1
            for c in range(3):
                shadow_canvas[:, :, c] = cv2.GaussianBlur(
                    shadow_canvas[:, :, c], (k, k), 0)
            shadow_canvas[:, :, 3] = cv2.GaussianBlur(
                shadow_canvas[:, :, 3], (k, k), 0)

        # Layer 2: Base strands
        base_canvas = np.zeros((h, w, 4), dtype=np.uint8)
        np.random.seed(43)
        clump_counter = 0
        clump_control = None
        for i in range(count):
            if i % cfg['clump_size'] == 0 or clump_control is None:
                clump_control = None
                clump_counter = 0
            strand = self._sample_strand(
                h, w, cx, hy, brow_y, left_temple_x, right_temple_x,
                cfg, hairstyle, mask_u8, shadow=False,
                clump_control=clump_control if clump_counter > 0 else None
            )
            if strand is None:
                continue
            if clump_counter == 0:
                clump_control = {
                    'angle': strand['base_angle'],
                    'length': strand['length'],
                    'sx': strand['points'][0][0],
                    'sy': strand['points'][0][1]
                }
            clump_counter += 1

            root_c = tuple(
                int(max(0, min(255, color_bgr[c] + np.random.randint(-16, 4))))
                for c in range(3)
            )
            tip_c = tuple(
                int(max(0, min(255, color_bgr[c] + np.random.randint(2, 18))))
                for c in range(3)
            )
            self._draw_bezier_strand_gradient(
                base_canvas, strand['points'], strand['thicknesses'],
                root_c, tip_c
            )

        # Layer 3: Highlights
        highlight_canvas = np.zeros((h, w, 4), dtype=np.uint8)
        hl_count = max(200, int(count * 0.08))
        np.random.seed(44)
        hl_color = tuple(min(255, int(c * 1.25 + 20)) for c in color_bgr)
        for _ in range(hl_count):
            strand = self._sample_strand(
                h, w, cx, hy, brow_y, left_temple_x, right_temple_x,
                cfg, hairstyle, mask_u8, shadow=False
            )
            if strand is None:
                continue
            th = [max(1, t - 1) for t in strand['thicknesses']]
            self._draw_bezier_strand(
                highlight_canvas, strand['points'], th, hl_color, highlight=True
            )

        # Layer 4: Flyaways
        fly_canvas = np.zeros((h, w, 4), dtype=np.uint8)
        fly_count = max(150, int(count * 0.06))
        np.random.seed(45)
        for _ in range(fly_count):
            spread = w * 0.22
            sx = int(cx + np.random.normal(0, spread))
            sy = int(np.random.uniform(hy - 10, brow_y - h * 0.05))
            if not (0 <= sx < w and 0 <= sy < h):
                continue
            if mask_u8[sy, sx] < 40:
                continue
            length = np.random.randint(4, min(20, cfg['max_len'] // 3))
            angle = np.random.normal(0, 0.8)
            pts = self._build_bezier_points(
                sx, sy, length, angle, h, w, cfg['curl'] * 1.5,
                cfg['gravity'] * 0.5, brow_y, hairstyle
            )
            if len(pts) < 2:
                continue
            var = np.random.randint(-12, 12)
            col = tuple(int(max(0, min(255, color_bgr[c] + var))) for c in range(3))
            self._draw_bezier_strand(fly_canvas, pts, [1] * len(pts), col)

        # Composite all layers
        result = self._composite_hair_layers(
            [shadow_canvas, base_canvas, highlight_canvas, fly_canvas]
        )
        return result

    def _sample_strand(self, h, w, cx, hy, brow_y, left_temple_x, right_temple_x,
                       cfg, hairstyle, mask_u8, shadow=False,
                       clump_control=None):
        """Sample a single strand with clumping support."""
        spread = w * 0.22
        if clump_control is not None and not shadow:
            sx = int(clump_control['sx'] + np.random.normal(0, w * 0.018))
            sy = int(clump_control['sy'] + np.random.normal(0, h * 0.012))
            base_angle = clump_control['angle'] + np.random.normal(0, 0.06)
            length = int(clump_control['length'] * np.random.uniform(0.75, 1.15))
        else:
            sx = int(cx + np.random.normal(0, spread))
            sy = int(np.random.uniform(hy - 15, hy + 25))
            base_angle = np.random.normal(0, 0.1)
            length = np.random.randint(cfg['min_len'], cfg['max_len'])

        if not (0 <= sx < w and 0 <= sy < h):
            return None
        if mask_u8[sy, sx] < (20 if shadow else 45):
            return None

        dist_c = abs(sx - cx) / (w * 0.5 + 1e-6)
        if hairstyle in ('fade', 'buzz'):
            side_f = max(0.25, 1.0 - dist_c ** 1.6)
        else:
            side_f = max(0.55, 1.0 - dist_c * 0.45)
        length = int(length * side_f)
        if length < 3:
            return None

        if not shadow:
            base_angle += dist_c * 0.35 * np.sign(sx - cx)
            depth = max(0, (sy - hy) / (h * 0.3 + 1e-6))
            base_angle += depth * 0.22 * np.sign(sx - cx)
            base_angle += np.random.normal(0, 0.08)

        pts = self._build_bezier_points(
            sx, sy, length, base_angle, h, w,
            cfg['curl'], cfg['gravity'], brow_y, hairstyle
        )
        if len(pts) < 2:
            return None

        n = len(pts)
        root_t = cfg['thick_root']
        tip_t = cfg['thick_tip']
        thicknesses = [
            max(1, int(root_t * (1.0 - i / max(1, n - 1)) + tip_t * (i / max(1, n - 1))))
            for i in range(n)
        ]

        return {
            'points': pts,
            'thicknesses': thicknesses,
            'base_angle': base_angle,
            'length': length
        n = len(pts)
        root_t = cfg['thick_root']
        tip_t = cfg['thick_tip']
        thicknesses = [
            max(1, int(root_t * (1.0 - i / max(1, n - 1)) + tip_t * (i / max(1, n - 1))))
            for i in range(n)
        ]

        return {
            'points': pts,
            'thicknesses': thicknesses,
            'base_angle': base_angle,
            'length': length
        }

    def _build_bezier_points(self, sx, sy, length, angle, h, w,
                             curl, gravity, brow_y, hairstyle):
        """Build a quadratic Bézier strand as a series of points."""
        points = [(sx, sy)]
        seg_len = np.random.randint(3, 7)
        num_segs = max(2, length // seg_len)

        px, py = sx, sy
        current_angle = angle

        for i in range(1, num_segs + 1):
            # Curl / wave and gravity
            wave = curl * np.sin(i * 0.4 + sx * 0.01)
            current_angle += wave
            # Gravity pulls strands down over time
            grav = gravity * (i / num_segs) ** 1.5
            # Hairstyle-specific directional bias
            if hairstyle in ('long', 'medium'):
                grav *= 1.3

            eff_angle = current_angle + grav
            dx = seg_len * np.sin(eff_angle)
            dy = seg_len * np.cos(eff_angle)

            px = int(px + dx)
            py = int(py + dy)

            if not (0 <= px < w and 0 <= py < h):
                break
            if py > brow_y + h * 0.015:
                break
            points.append((px, py))

        return points

    def _draw_bezier_strand(self, canvas, points, thicknesses, color,
                            shadow=False, highlight=False):
        """Draw a single strand (polyline approximation of Bézier)."""
        for i in range(len(points) - 1):
            t = i / max(1, len(points) - 2)
            thick = thicknesses[min(i, len(thicknesses) - 1)]

            # Shadow: darker, thicker, more transparent
            # Highlight: lighter, thinner, slightly additive
            if shadow:
                thick = max(2, thick + 1)
                alpha_mult = 0.35
            elif highlight:
                thick = max(1, thick - 1)
                alpha_mult = 0.55
            else:
                alpha_mult = 0.9

            p1 = points[i]
            p2 = points[i + 1]

            # Draw line with anti-aliasing
            overlay = canvas.copy()
            cv2.line(overlay, p1, p2, color, thick, cv2.LINE_AA)

            # Blend into canvas with alpha control
            mask = np.zeros((canvas.shape[0], canvas.shape[1]), dtype=np.uint8)
            cv2.line(mask, p1, p2, 255, thick, cv2.LINE_AA)
            mask_f = mask.astype(np.float32) / 255.0 * alpha_mult

            for c in range(3):
                canvas[:, :, c] = np.clip(
                    canvas[:, :, c].astype(np.float32) *
                    (1.0 - mask_f) + color[c] * mask_f, 0, 255
                ).astype(np.uint8)
            canvas[:, :, 3] = np.clip(
                canvas[:, :, 3].astype(np.float32) + mask_f * 255 * 0.5, 0, 255
            ).astype(np.uint8)

    def _draw_bezier_strand_gradient(self, canvas, points, thicknesses,
                                     root_color, tip_color):
        """Draw strand with root-to-tip color gradient."""
        for i in range(len(points) - 1):
            t = i / max(1, len(points) - 2)
            thick = thicknesses[min(i, len(thicknesses) - 1)]
            col = tuple(int(root_color[c] * (1 - t) + tip_color[c] * t)
                        for c in range(3))
            p1 = points[i]
            p2 = points[i + 1]

            mask = np.zeros((canvas.shape[0], canvas.shape[1]), dtype=np.uint8)
            cv2.line(mask, p1, p2, 255, thick, cv2.LINE_AA)
            mask_f = mask.astype(np.float32) / 255.0 * 0.92

            for c in range(3):
                canvas[:, :, c] = np.clip(
                    canvas[:, :, c].astype(np.float32) *
                    (1.0 - mask_f) + col[c] * mask_f, 0, 255
                ).astype(np.uint8)
            canvas[:, :, 3] = np.clip(
                canvas[:, :, 3].astype(np.float32) + mask_f * 255 * 0.55, 0, 255
            ).astype(np.uint8)

    def _composite_hair_layers(self, layer_rgba_list):
        """Composite multiple RGBA canvases bottom-to-top."""
        if not layer_rgba_list:
            return np.zeros((1, 1, 4), dtype=np.uint8)
        h, w = layer_rgba_list[0].shape[:2]
        result = np.zeros((h, w, 4), dtype=np.uint8)

        for layer in layer_rgba_list:
            if layer.shape[0] != h or layer.shape[1] != w:
                continue
            rgb = layer[:, :, :3].astype(np.float32)
            alpha = layer[:, :, 3].astype(np.float32) / 255.0

            for c in range(3):
                result[:, :, c] = np.clip(
                    result[:, :, c].astype(np.float32) * (1.0 - alpha * 0.85) +
                    rgb[:, :, c] * alpha * 0.85, 0, 255
                ).astype(np.uint8)
            result[:, :, 3] = np.clip(
                result[:, :, 3].astype(np.float32) +
                alpha * 255 * 0.6, 0, 255
            ).astype(np.uint8)

        return result

    def _blend_hair_layers(self, base_layer, procedural_layer):
        """Blend texture base with procedural detail."""
        h, w = procedural_layer.shape[:2]
        if base_layer.shape[0] != h or base_layer.shape[1] != w:
            base_layer = cv2.resize(base_layer, (w, h))

        base_rgb = base_layer[:, :, :3].astype(np.float32)
        base_alpha = base_layer[:, :, 3].astype(np.float32) / 255.0 if base_layer.shape[2] == 4 else np.ones((h, w))

        proc_rgb = procedural_layer[:, :, :3].astype(np.float32)
        proc_alpha = procedural_layer[:, :, 3].astype(np.float32) / 255.0

        # Add procedural detail on top of base texture
        out_rgb = base_rgb * 0.5 + proc_rgb * 0.5
        out_a = np.clip(base_alpha + proc_alpha * (1.0 - base_alpha
