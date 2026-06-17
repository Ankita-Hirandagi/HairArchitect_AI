import os

filepath = 'c:/Users/hp/Desktop/hairr/backend/app.py'

with open(filepath, 'r') as f:
    content = f.read()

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

new_block = '''        # Use procedural hair simulation directly (reliable, fast, no external API)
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
    with open(filepath, 'w') as f:
        f.write(content)
    print('SUCCESS: Replaced Replicate with procedural hair')
else:
    print('ERROR: Could not find old block')
    idx = content.find('Try Replicate')
    if idx >= 0:
        print(f'Found "Try Replicate" at index {idx}')
        print('Snippet:', repr(content[idx:idx+100]))
    else:
        print('"Try Replicate" not found at all')
