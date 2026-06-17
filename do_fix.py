with open('c:/Users/hp/Desktop/hairr/backend/app.py', 'r') as f:
    lines = f.readlines()

# Lines 220-243 in 1-indexed = 219-242 in 0-indexed
start_line = 219
end_line = 242

new_lines = [
    '        # Use procedural hair simulation directly (reliable, no external API needed)\n',
    '        result_img = hair_service.simulate_hair(\n',
    '            image=img,\n',
    '            landmarks=landmarks,\n',
    '            hairline=hairline,\n',
    '            density=float(density),\n',
    '            hairline_adjustment=float(hairline_adjustment),\n',
    '            hair_color=hair_color,\n',
    '            hairstyle=hairstyle\n',
    '        )\n',
    '        image_url = f"data:image/png;base64,{encode_image_to_base64(result_img)}"\n',
]

result = lines[:start_line] + new_lines + lines[end_line+1:]

with open('c:/Users/hp/Desktop/hairr/backend/app.py', 'w') as f:
    f.writelines(result)

print('Done')
