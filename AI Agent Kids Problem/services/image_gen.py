# services/image_gen.py
import os, requests, uuid
from typing import Optional
from io import BytesIO
from PIL import Image

# SDXL base model (genel amaçlı, güzel illüstrasyonlar)
HF_API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"

def generate_image_sync(prompt: str, out_dir: str = "data/images", api_token: Optional[str] = None) -> str:
    """
    Hugging Face Inference API ile senkron görsel üretir, PNG'yi diske kaydeder ve dosya yolunu döndürür.
    Gereken ortam değişkeni: HF_API_TOKEN
    """
    token = api_token or os.environ.get("HF_API_TOKEN")
    if not token:
        raise RuntimeError("HF_API_TOKEN not set. Please add it to .env or pass api_token")

    os.makedirs(out_dir, exist_ok=True)

    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "inputs": prompt,  # basit kullanım: tek alan
    }

    r = requests.post(HF_API_URL, headers=headers, json=payload, timeout=120)
    if r.status_code != 200:
        # Hata durumunda kısaltılmış metin
        snippet = (r.text or "")[:200]
        raise RuntimeError(f"Hugging Face API error {r.status_code}: {snippet}")

    # Başarılı durumda genelde image bytes döner; bazı durumlarda json hata objesi gelebilir
    content_type = r.headers.get("content-type", "")
    if "application/json" in content_type:
        raise RuntimeError(f"HF response (JSON): {r.text}")

    # Bytes -> PIL Image -> PNG kaydet
    img = Image.open(BytesIO(r.content)).convert("RGB")
    file_path = os.path.join(out_dir, f"{uuid.uuid4().hex}.png")
    img.save(file_path, format="PNG")
    return file_path
