import os

filepath = 'c:/Users/hp/Desktop/hairr/backend/app.py'

with open(filepath, 'r') as f:
    content = f.read()

# Replace the Replicate try/except block with direct procedural call
old_block = '''        # Try Replicate AI first, fallback to procedural hair engine
        try:
            # Generate segmentation mask for SDXL
            seg_mask = create_head_mask(img)
            image_url = generate_ai_hair(
                image=img,
                mask=seg_mask,
                density=density,
                hair_color=hair_color,
                hairstyle=hairstyle
            )
        except Exception as e:
            logger.warning(f"Replicate unavailable ({e}), using procedural hair fallback")
            # Use the new face-aligned procedural hair simulation
            result_img = hair_service.simulate_hair(
                image=img,
                landmarks=landmarks,
                hairline=hairline,
                density=float(density),
                hairline_adjustment=float(hairline_adjustment),
                hair_color=hair_color,
                hairstyle=hairstyle
            )
            image_url = f"data:image/png;base64,{encode_image_to_base64(result_img)}"
'''

new_block = '''        # Use procedural hair simulation directly (reliable, no external API needed)
        result_img = hair_service.simulate_hair(
            image=img,
            landmarks=landmarks,
            hairline=hairline,
            density=float(density),
            hairline_adjustment=float(hairline_adjustment),
            hair_color=hair_color,
            hairstyle=hairstyle
        )
        image_url = f"data:image/png;base64,{encode_image_to_base64(result_img)}"
'''

if old_block in content:
    content = content.replace(old_block, new_block)
    print('Replaced Replicate with procedural')
else:
    print('Old block not found, checking current state...')
    if 'generate_ai_hair' in content:
        print('generate_ai_hair still in file')
    else:
        print('generate_ai_hair not found - may already be fixed')

# Also disable cache for testing
if 'if cached:' in content:
    content = content.replace(
        '''        cached = result_cache.get(cache_key)
        if cached:
            logger.info("Returning cached simulation result")
            return cached''',
        '''        # Cache disabled for testing
        # cached = result_cache.get(cache_key)
        # if cached:
        #     logger.info("Returning cached simulation result")
        #     return cached'''
    )
    print('Cache disabled')

with open(filepath, 'w') as f:
    f.write(content)

print('Done')
