import requests
import base64
import os
import sys
import zipfile
import shutil
import tempfile

API_URL = "http://localhost:7860/sdapi/v1/extra-single-image"

def upscale_image(input_path, output_path):
    with open(input_path, "rb") as f:
        img_base64 = base64.b64encode(f.read()).decode()
    payload = {
        "image": img_base64,
        "resize_mode": 0,
        "upscaling_resize": 1.25,
        "upscaler_1": "4x-AnimeSharp",
        "upscaler_2": "None",
        "extras_upscaler_2_visibility": 0,
    }
    response = requests.post(API_URL, json=payload)
    if response.status_code == 200:
        result = response.json()
        with open(output_path, "wb") as f:
            f.write(base64.b64decode(result["image"]))
        return True
    return False

# Pedir ruta
ruta = input("Pega la ruta de la carpeta o ZIP: ").strip()

# Si es ZIP, extraer primero
if ruta.endswith('.zip'):
    temp_dir = tempfile.mkdtemp()
    with zipfile.ZipFile(ruta, 'r') as z:
        z.extractall(temp_dir)
    # Buscar PNGs en subcarpetas
    images = []
    for root, dirs, files in os.walk(temp_dir):
        for f in files:
            if f.lower().endswith('.png'):
                images.append(os.path.join(root, f))
    output_zip = ruta.replace('.zip', '_upscaled.zip')
    is_zip = True
else:
    images = [os.path.join(ruta, f) for f in os.listdir(ruta) if f.lower().endswith('.png')]
    up_dir = os.path.join(ruta, "up")
    os.makedirs(up_dir, exist_ok=True)
    is_zip = False

if not images:
    print("No hay PNGs")
    sys.exit()

print(f"\nUpscaling {len(images)} imágenes...\n")

clean = []
for i, img_path in enumerate(images):
    name = os.path.basename(img_path)
    if is_zip:
        output = os.path.join(temp_dir, "up_" + name)
    else:
        output = os.path.join(up_dir, name)
    
    print(f"[{i+1}/{len(images)}] {name}...", end=" ")
    if upscale_image(img_path, output):
        clean.append(output)
        print("✅")
    else:
        print("❌")

# Si fue ZIP, crear ZIP de salida
if is_zip:
    with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as z:
        for fp in clean:
            z.write(fp, os.path.basename(fp))
    shutil.rmtree(temp_dir)
    print(f"\n✅ ZIP guardado: {output_zip}")
else:
    print(f"\n✅ Imágenes en: {up_dir}")