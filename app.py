import streamlit as st

ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def shift_char(ch: str, shift: int) -> str:
    """Shift English letters while preserving case; leave other characters unchanged."""
    if ch.upper() not in ALPHA or len(ch) != 1:
        return ch

    base = ord("A") if ch.isupper() else ord("a")
    return chr((ord(ch) - base + shift) % 26 + base)


def caesar(text: str, shift: int, decrypt: bool = False) -> str:
    amount = -shift if decrypt else shift
    return "".join(shift_char(ch, amount) for ch in text)


def clean_key(key: str) -> str:
    return "".join(ch for ch in key.upper() if ch in ALPHA)


def vigenere(text: str, key: str, decrypt: bool = False) -> str:
    key = clean_key(key)
    if not key:
        raise ValueError("اكتب مفتاحًا يحتوي على حرف إنجليزي واحد على الأقل.")

    result = []
    key_index = 0

    for ch in text:
        if ch.upper() in ALPHA and len(ch) == 1:
            shift = ALPHA.index(key[key_index % len(key)])
            if decrypt:
                shift = -shift
            result.append(shift_char(ch, shift))
            key_index += 1
        else:
            result.append(ch)

    return "".join(result)


def caesar_brute_force(text: str):
    return [(shift, caesar(text, shift, decrypt=True)) for shift in range(1, 26)]


st.set_page_config(
    page_title="Cipher Studio | أداة التشفير",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'Cairo', sans-serif; }
    .stApp { background: linear-gradient(135deg, #0b1220 0%, #111c31 55%, #14243b 100%); }
    [data-testid="stHeader"] { background: rgba(0,0,0,0); }
    [data-testid="stSidebar"] { background: #0d1728; }
    .hero {
        padding: 1.6rem 1.8rem; border: 1px solid rgba(148,163,184,.22);
        border-radius: 22px; background: linear-gradient(120deg, rgba(30,64,175,.32), rgba(15,118,110,.20));
        margin-bottom: 1.3rem;
    }
    .hero h1 { color: #f8fafc; font-size: 2.25rem; margin: 0; font-weight: 800; }
    .hero p { color: #cbd5e1; margin: .45rem 0 0; font-size: 1rem; }
    .hint { color: #94a3b8; font-size: .9rem; }
    div[data-testid="stMetric"] {
        background: rgba(30,41,59,.72); border: 1px solid rgba(148,163,184,.18);
        padding: 14px; border-radius: 14px;
    }
    .stButton > button {
        border-radius: 12px; min-height: 2.8rem; font-weight: 700;
        border: 1px solid rgba(96,165,250,.35);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero" dir="rtl">
      <h1>🔐 Cipher Studio</h1>
      <p>استوديو بسيط واحترافي لتشفير وفك تشفير النصوص باستخدام Caesar وVigenère</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("## ⚙️ إعدادات الأداة")
    method = st.radio("نوع التشفير", ["Caesar", "Vigenère"], horizontal=False)
    action = st.radio("العملية", ["تشفير Encrypt", "فك التشفير Decrypt"])
    st.divider()
    st.markdown("### 💡 تلميح")
    if method == "Caesar":
        st.caption("استخدم رقمًا لتحديد عدد خطوات تحريك كل حرف.")
    else:
        st.caption("استخدم كلمة مفتاحية إنجليزية. ستتكرر تلقائيًا لتناسب طول النص.")
    st.caption("الأداة تعمل على الحروف الإنجليزية A–Z، وتحافظ على المسافات وعلامات الترقيم.")

left, right = st.columns([1.1, 0.9], gap="large")

with left:
    st.markdown("### ✍️ أدخل النص")
    text_input = st.text_area(
        "النص المراد معالجته",
        placeholder="اكتب أو الصق النص هنا...\nمثال: HELLO WORLD",
        height=220,
        label_visibility="collapsed",
    )

    parameter = None
    if method == "Caesar":
        parameter = st.number_input("قيمة الإزاحة Shift", min_value=-100000, max_value=100000, value=3, step=1)
    else:
        parameter = st.text_input("المفتاح Key", placeholder="مثال: KEY")

    run = st.button("✨ تنفيذ العملية", type="primary", use_container_width=True)

with right:
    st.markdown("### 📌 النتيجة")
    if run:
        if not text_input.strip():
            st.warning("اكتب نصًا أولًا ثم نفّذ العملية.")
        else:
            try:
                decrypting = action.startswith("فك")
                if method == "Caesar":
                    output = caesar(text_input, int(parameter), decrypt=decrypting)
                else:
                    output = vigenere(text_input, parameter, decrypt=decrypting)

                st.session_state["cipher_output"] = output
                st.session_state["cipher_method"] = method
                st.success("تم تنفيذ العملية بنجاح.")
            except ValueError as error:
                st.error(str(error))

    output = st.session_state.get("cipher_output", "")
    if output:
        st.text_area("النص الناتج", value=output, height=220, key="output_display", disabled=True, label_visibility="collapsed")
        st.code(output, language=None)
        st.download_button(
            "⬇️ تنزيل النتيجة كملف TXT",
            data=output.encode("utf-8"),
            file_name="cipher_result.txt",
            mime="text/plain",
            use_container_width=True,
        )
    else:
        st.info("ستظهر النتيجة هنا بعد تنفيذ العملية.")
        st.markdown('<p class="hint">يمكنك نسخ النص الناتج من مربع النتيجة.</p>', unsafe_allow_html=True)

st.divider()

with st.expander("🧪 تجربة Brute Force على Caesar"):
    st.write("أدخل نصًا مشفّرًا بـ Caesar، وستعرض الأداة كل احتمالات فك التشفير من الإزاحة 1 إلى 25.")
    brute_text = st.text_input("النص المشفّر", placeholder="مثال: KHOOR")
    if st.button("عرض جميع الاحتمالات", use_container_width=True):
        if not brute_text.strip():
            st.warning("اكتب النص المشفّر أولًا.")
        else:
            rows = caesar_brute_force(brute_text)
            st.dataframe(
                [{"Shift": shift, "الناتج المحتمل": result} for shift, result in rows],
                use_container_width=True,
                hide_index=True,
            )

with st.expander("📘 كيف تعمل الخوارزميات؟"):
    st.markdown(
        """
        - **Caesar:** تحريك كل حرف بعدد ثابت من الخانات.
        - **Vigenère:** استخدام حروف المفتاح لتحديد مقدار إزاحة مختلف لكل حرف.
        - **Brute Force:** تجربة جميع إزاحات Caesar الممكنة وعرض النتائج.

        **ملاحظة أمنية:** هذه خوارزميات تعليمية تاريخية، وليست مناسبة لحماية كلمات المرور أو البيانات الحساسة.
        """
    )

st.markdown(
    '<p style="text-align:center;color:#94a3b8;font-size:.82rem;margin-top:2rem">Cipher Studio · Educational Cryptography Project</p>',
    unsafe_allow_html=True,
)
