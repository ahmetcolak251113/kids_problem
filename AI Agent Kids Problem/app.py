# app.py
import os
import streamlit as st
from dotenv import load_dotenv
from kids_agent_core import run_chat_step, KIDS_SYSTEM_PROMPT
from storage.sessions import list_sessions, create_session, load_session, save_session, delete_session
from services.image_gen import generate_image_sync  # <-- yeni

st.set_page_config(page_title="Hikâyeli Öğrenme Asistanı", layout="wide")
st.title("📚 Hikâyeli Öğrenme Asistanı")

with st.sidebar:
    st.header("Ayarlar")
    load_dotenv()
    default_key = os.environ.get("GEMINI_API_KEY", "")
    api_key = st.text_input("GEMINI_API_KEY", value=default_key, type="password")

    # Hugging Face API anahtarı (görsel üretimi için)
    default_hf = os.environ.get("HF_API_TOKEN", "")
    hf_token = st.text_input("HF_API_TOKEN (Hugging Face)", value=default_hf, type="password")

    # Görsel üretim ayarı
    auto_visualize = st.checkbox("Hikâyeyi görselleştir (otomatik)", value=True)

    st.caption("⚠️ API anahtarları yerel olarak bu cihazda kullanılır.")

    st.divider()
    st.subheader("Geçmiş Sohbetler")

    sessions = list_sessions()
    options = { s["title"]: s["id"] for s in sessions } if sessions else {}
    selected_title = st.selectbox(
        "Sohbet Seç",
        options=list(options.keys()) if options else ["(Kayıt yok)"],
        index=0
    )

    if st.button("➕ Yeni Sohbet"):
        created = create_session("Yeni Sohbet")
        st.session_state.session_id = created["id"]
        st.session_state.messages = []
        st.session_state.title = created["title"]
        st.rerun()

    if options and selected_title in options:
        chosen_id = options[selected_title]
        if st.button("📂 Bu Sohbeti Aç"):
            data = load_session(chosen_id)
            if data:
                st.session_state.session_id = data["id"]
                st.session_state.messages = data.get("messages", [])
                st.session_state.title = data.get("title", "Sohbet")
                st.success("Sohbet yüklendi.")
                st.rerun()

    st.divider()
    if "title" in st.session_state:
        new_title = st.text_input("Sohbet Adı", value=st.session_state.title)
        if st.button("Yeniden Adlandır"):
            if "session_id" in st.session_state and st.session_state.session_id:
                save_session(st.session_state.session_id, st.session_state.get("messages", []), new_title)
                st.session_state.title = new_title
                st.success("Ad güncellendi.")
                st.rerun()

    if st.button("🗑️ Seçili Sohbeti Sil"):
        if "session_id" in st.session_state and st.session_state.session_id:
            delete_session(st.session_state.session_id)
            st.session_state.clear()
            st.success("Sohbet silindi.")
            st.rerun()

# Varsayılan oturum oluştur
if "session_id" not in st.session_state:
    created = create_session("Yeni Sohbet")
    st.session_state.session_id = created["id"]
    st.session_state.messages = []
    st.session_state.title = created["title"]

st.caption("🎯 İpucu: Bir konu yazın; asistan onu küçük bir hikâyeyle anlatacak. İsterseniz görselleştirin!")

# Mesajları göster (metin + varsa görsel)
for msg in st.session_state.messages:
    role = "user" if msg.get("role") == "user" else "assistant"
    with st.chat_message(role):
        if "content" in msg and msg["content"]:
            st.write(msg["content"])
        # görsel mesajı ise
        if "image_path" in msg and msg["image_path"]:
            st.image(msg["image_path"], use_container_width=True)

# Chat girişi
user_input = st.chat_input("Bir soru ya da konu yazın (örn: 'Kütle çekimi nedir?')")
if user_input:
    if not api_key:
        st.error("Lütfen geçerli bir GEMINI_API_KEY girin (sol menü).")
    else:
        with st.chat_message("user"):
            st.write(user_input)

        # 1) Asistan cevabını üret
        updated = run_chat_step(
            api_key=api_key,
            messages=st.session_state.messages,
            user_text=user_input,
            system_prompt=KIDS_SYSTEM_PROMPT,
            verbose=False,
        )
        st.session_state.messages = updated

        # 2) Son asistan mesajını çiz
        last = st.session_state.messages[-1] if st.session_state.messages else None
        if last and last["role"] == "assistant":
            with st.chat_message("assistant"):
                st.write(last["content"])

            # 3) Otomatik görselleştirme seçiliyse ve HF anahtarı varsa, görsel üret
            if auto_visualize and hf_token:
                with st.spinner("🎨 Hikâye görselleştiriliyor..."):
                    try:
                        # Hikâyeden basit bir görsel promptu oluştur
                        # (Basit yöntem: direkt metni geç; dilersen burada özetleyip sahne odaklı prompt üretebilirsin)
                        prompt_for_image = (
                            "Children's book illustration, soft colors, friendly characters. "
                            "Detailed scene: " + (last["content"][:900] if last["content"] else "A simple story scene.")
                        )
                        img_path = generate_image_sync(prompt_for_image, api_token=hf_token)

                        # Görseli ayrı bir mesaj olarak sohbete ekle ve göster
                        img_msg = {"role": "assistant", "content": "📷 Hikâye görselleştirildi.", "image_path": img_path}
                        st.session_state.messages.append(img_msg)
                        with st.chat_message("assistant"):
                            st.image(img_path, use_container_width=True)

                    except Exception as e:
                        err_msg = f"Görsel oluşturulamadı: {e}"
                        st.session_state.messages.append({"role": "assistant", "content": err_msg})
                        with st.chat_message("assistant"):
                            st.error(err_msg)

        # 4) İlk mesajdan başlık üret (boşsa)
        if st.session_state.title in (None, "", "Yeni Sohbet"):
            st.session_state.title = (user_input[:40] + "…") if len(user_input) > 40 else user_input

        # 5) Oturumu diske kaydet (metin + varsa görsellerin yoluyla birlikte)
        save_session(
            st.session_state.session_id,
            st.session_state.messages,
            st.session_state.title
        )
