# kids_agent_core.py
import time, re
from typing import List, Dict
from google import genai
from google.genai import types

# Çocuklara uygun, hikâyeleştiren sistem prompt
KIDS_SYSTEM_PROMPT = """
Sen ilkokul ve ortaokul öğrencilerine yardımcı olan bir öğretmensin.
Cevaplarını kısa, basit ve anlaşılır tut. Teknik jargondan kaçın.
Her zaman konuyu küçük bir HİKÂYE ile açıkla: gündelik hayat örnekleri, kahramanlar, diyaloglar kullan.
Gerekirse adım adım anlat, benzetmeler yap. İstersen minik bir soru sorarak bitir (anlayıp anlamadığını kontrol etmek için).

Kurallar:
- Yumuşak, motive edici bir üslup kullan.
- Gereksiz ayrıntı verme; 1-3 kısa paragraf veya 3-6 maddelik liste idealdir.
- Varsa sembol/işaretleri basitçe açıkla.
- Asla korkutma, küçük düşürme ya da aşağılayıcı ifadeler kullanma.
"""

def _extract_retry_delay_seconds(error_text: str, default_sec: int = 10) -> int:
    m = re.search(r'"retryDelay"\s*:\s*"(\d+)s"', error_text)
    return int(m.group(1)) if m else default_sec

def _to_genai_messages(history: List[Dict[str, str]]) -> List[types.Content]:
    """
    Bizim sakladığımız mesaj formatını (role: 'user'/'assistant', content: str)
    Google GenAI 'types.Content' listesine dönüştürür.
    'assistant' -> role='model' olacak şekilde eşler.
    """
    result = []
    for msg in history:
        role = msg.get("role", "user")
        text = msg.get("content", "")
        genai_role = "model" if role == "assistant" else "user"
        try:
            part = types.Part.from_text(text=text)
        except AttributeError:
            part = types.Part(text=text)
        result.append(types.Content(role=genai_role, parts=[part]))
    return result

def run_chat_step(
    api_key: str,
    messages: List[Dict[str, str]],
    user_text: str,
    system_prompt: str = KIDS_SYSTEM_PROMPT,
    model_name: str = "gemini-2.0-flash-001",
    verbose: bool = False,
) -> List[Dict[str, str]]:
    """
    Tek bir chat adımı çalıştırır:
    - Kullanıcı mesajını ekler
    - Tam geçmişle modele çağrı yapar
    - Asistan cevabını ekler
    Dönüş: güncellenmiş 'messages' (list of {role, content})
    """
    # 1) kullanıcı mesajını ekle
    messages.append({"role": "user", "content": user_text})

    # 2) GenAI istemcisi
    client = genai.Client(api_key=api_key)

    # 3) Geçmişi Content listesine çevir
    genai_messages = _to_genai_messages(messages)

    # 4) Basit rate-limit geri deneme (429 için)
    max_attempts = 3
    response = None
    for attempt in range(1, max_attempts + 1):
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=genai_messages,
                config=types.GenerateContentConfig(system_instruction=system_prompt),
            )
            break
        except Exception as e:
            txt = str(e)
            if "RESOURCE_EXHAUSTED" in txt or "429" in txt:
                delay = _extract_retry_delay_seconds(txt, default_sec=10)
                if verbose:
                    print(f"Rate limited; retrying in ~{delay}s (attempt {attempt}/{max_attempts})")
                time.sleep(delay)
                continue
            # farklı bir hata: mesajlara hata notu olarak yaz
            messages.append({"role": "assistant", "content": f"Üzgünüm, bir hata oluştu: {e}"})
            return messages

    if response is None:
        messages.append({"role": "assistant", "content": "Üzgünüm, şu an yanıt veremedim."})
        return messages

    # 5) model cevabını ekle
    assistant_text = response.text or "…"
    messages.append({"role": "assistant", "content": assistant_text})
    return messages
