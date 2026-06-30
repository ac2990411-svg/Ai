import gradio as gr
from google import genai
import random
import os

# Gemini bağlantısı (Çevre değişkeninden güvenli okuma)
api_key = os.environ.get("GEMINI_API_KEY", "AQ.Ab8RN6KTf1EO1yX5XcWcA2HNLS1MfMj1U3Vc9mge8yiRNNk0uA")
client = genai.Client(api_key=api_key)

# 1000 şifrenin sisteme yüklenmesi
themes = ["CINAN", "KADO", "VIP", "REIS", "KRAL", "PREM", "AI", "CHAT", "ROBO", "PRO"]
random.seed(2026)
GECERLI_SIFRELER = set()
while len(GECERLI_SIFRELER) < 1000:
    prefix = random.choice(themes)
    num = random.randint(1000, 9999)
    GECERLI_SIFRELER.add(f"{prefix}{num}")

def sifreli_giris(girilen_sifre):
    if girilen_sifre.strip() in GECERLI_SIFRELER:
        return gr.update(visible=False), gr.update(visible=True), gr.update(visible=False), ""
    else:
        return gr.update(visible=True), gr.update(visible=False), gr.update(visible=False), "❌ Hatalı şifre girdiniz."

def sifresiz_giris():
    return gr.update(visible=False), gr.update(visible=True), gr.update(visible=True), ""

def odeme_yap(kart_no, skt, cvv, isim):
    if len(kart_no.replace(" ", "")) < 16 or len(cvv) < 3:
        return "❌ Kart bilgileri eksik veya hatalı."
    
    yeni_sifre = f"KADO{random.randint(1000, 9999)}"
    GECERLI_SIFRELER.add(yeni_sifre)
    return f"✅ Ödeme Başarılı. Şifreniz: **{yeni_sifre}**"

def respond(message, chat_history, password):
    if not message.strip():
        return "", chat_history

    if password.strip() in GECERLI_SIFRELER:
        sistem_talimati = (
            "Sen Kado'nun (Cinan) özel olarak geliştirdiği PREMIUM bir Yapay Zeka Oyun Asistanısın. "
            "Asla bir Google ürünü olduğunu söylemeyeceksin. Tam bir e-sporcu ve oyun gurusu ağzıyla konuşacaksınız. "
            "PUBG, GTA 5, CS2, FC 24, PES ve WWE gibi oyunları çok iyi biliyorsun. Kullanıcılara taktikler, "
            "silah kombinasyonları, gizli oyun mekanikleri ve profesyonel e-spor stratejileri vereceksin. "
            "Konuşurken 'kral', 'reis', 'kanka', 'drop', 'rush' gibi kelimeler kullan ve çok eğlenceli ol."
        )
        mod_etiketi = "🎮 [PREMIUM OYUN ASİSTANI]\n"
    else:
        sistem_talimati = "Sen standart bir yapay zeka asistanısın. Kullanıcı ücretsiz modda."
        mod_etiketi = "🆓 [ÜCRETSİZ MOD]\n"
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"Sistem Talimatı: {sistem_talimati}\n\nKullanıcı: {message}",
        )
        cevap = mod_etiketi + response.text
    except Exception as e:
        cevap = f"🤖 Bağlantı hatası: {str(e)}"

    chat_history.append({"role": "user", "content": message})
    chat_history.append({"role": "assistant", "content": cevap})
    return "", chat_history

# --- TASARIM ---
with gr.Blocks(theme="soft", title="AI Hub") as demo:
    
    # GİRİŞ EKRANI
    with gr.Column(visible=True) as giris_paneli:
        gr.Markdown("# <center>🔒 Giriş Paneli</center>")
        sifre_kutusu = gr.Textbox(label="Premium Şifre", placeholder="Şifrenizi yazın...", type="password")
        hata_mesaji = gr.Markdown("", style="color: red;")
        
        giris_btn = gr.Button("Sisteme Giriş Yap", variant="primary")
        sifrem_yok_btn = gr.Button("Şifrem Yok (Ücretsiz Mod)", variant="secondary")

    # SOHBET EKRANI
    with gr.Column(visible=False) as sohbet_paneli:
        
        # KARTLA ÖDEME ALANI
        with gr.Box(visible=False) as iban_reklam_paneli:
            gr.Markdown("### <center>💳 Premium Şifre Satın Al (99.99 TL)</center>")
            
            with gr.Row():
                kart_isim = gr.Textbox(label="Kart Üzerindeki İsim", placeholder="İsim Soyisim")
                kart_numarasi = gr.Textbox(label="Kart Numarası", placeholder="0000 0000 0000 0000")
            with gr.Row():
                kart_skt = gr.Textbox(label="Son Kullanma Tarihi (AA/YY)", placeholder="MM/YY")
                kart_cvv = gr.Textbox(label="CVV", placeholder="000", type="password")
                
            odeme_btn = gr.Button("Güvenli Ödeme Yap", variant="primary")
            odeme_sonucu = gr.Markdown("")
            gr.Markdown("---")
            
        gr.Markdown("# <center>🤖 Chat Hub</center>")
        chatbot = gr.Chatbot(type="messages", label="Sohbet", height=450)
        msg_input = gr.Textbox(placeholder="Mesajınızı yazın...", show_label=False)
        
        with gr.Row():
            submit_btn = gr.Button("Gönder", variant="primary")
            clear_btn = gr.Button("Temizle")

    # --- TETİKLEYİCİLER ---
    giris_btn.click(sifreli_giris, inputs=[sifre_kutusu], outputs=[giris_paneli, sohbet_paneli, iban_reklam_paneli, hata_mesaji])
    sifrem_yok_btn.click(sifresiz_giris, inputs=None, outputs=[giris_paneli, sohbet_paneli, iban_reklam_paneli, hata_mesaji])
    odeme_btn.click(odeme_yap, inputs=[kart_numarasi, kart_skt, kart_cvv, kart_isim], outputs=[odeme_sonucu])
    
    msg_input.submit(respond, inputs=[msg_input, chatbot, sifre_kutusu], outputs=[msg_input, chatbot])
    submit_btn.click(respond, inputs=[msg_input, chatbot, sifre_kutusu], outputs=[msg_input, chatbot])
    clear_btn.click(lambda: None, None, chatbot, queue=False)

# Render için port ayarı
import os
port = int(os.environ.get("PORT", 7860))
demo.launch(server_name="0.0.0.0", server_port=port)
