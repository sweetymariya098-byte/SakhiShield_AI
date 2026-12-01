import streamlit as st
import pandas as pd
from datetime import date, datetime
from html import escape
from languages import LANGUAGES, LANG_CODES, RTL_LANGUAGES, iso, t, t_lang
from voice import speak_button, speech_input
from brain import sakhi_reply
import bhashini_api as bhashini
import llm_api

st.set_page_config(
    page_title="SakhiShield AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Academic MVP prototype. No real complaint delivery, GPS tracking, or emergency alerts.
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Ol+Chiki&family=Noto+Sans+Meetei+Mayek&display=swap');
.stApp {font-family: 'Source Sans', 'Source Sans Pro', 'Nirmala UI', 'Noto Sans Ol Chiki', 'Noto Sans Meetei Mayek', sans-serif;}
.block-container {padding-top: 1.4rem; padding-bottom: 2rem;}
div.stButton > button {width: 100%; min-height: 3.6rem; font-size: 1.1rem; border-radius: 14px;}
.help-card {padding: 1.2rem 1.4rem; border-radius: 16px; background: #fff2f7;
            border: 2px solid #a84478; font-size: 1.4rem; line-height: 1.7;}
.hero {padding: 1.25rem 1.5rem; border-radius: 16px;
       background: linear-gradient(110deg, #67264f, #a84478); color: white;}
.hero h1 {color: white; margin: 0 0 .35rem 0;}
.hero p {color: #fff0f7; margin: 0;}
.small-note {padding: .8rem 1rem; border-left: 4px solid #a84478;
             background: #fff2f7; border-radius: 8px;}
</style>
""", unsafe_allow_html=True)

if "reports" not in st.session_state:
    st.session_state.reports = []
GREETING = "Hello. I am here to listen without judgement. You decide what to share."
if "chat" not in st.session_state:
    st.session_state.chat = [("Sakhi", GREETING, "English")]   # (who, shown text, language of the text)
    st.session_state.chat_en = [("Sakhi", GREETING)]            # what the reply brain reads
if "mic_n" not in st.session_state:
    st.session_state.mic_n = 0


def play_audio(audio_bytes):
    try:
        st.audio(audio_bytes, format="audio/wav", autoplay=True)
    except TypeError:
        st.audio(audio_bytes, format="audio/wav")


def listen_widget(text, text_lang, key):
    """Listen button: Bhashini voice when connected, otherwise the device's own voice."""
    if bhashini.ready() and text_lang not in ("English", "Hindi"):
        if st.button("🔊 " + t("listen"), key=key):
            audio_bytes = bhashini.tts(text, iso(text_lang))
            if audio_bytes:
                play_audio(audio_bytes)
            else:
                st.caption("Could not make the audio just now.")
    else:
        speak_button(text, LANG_CODES[text_lang], label=t("listen"))

if "commute" not in st.session_state:
    st.session_state.commute = False

# Synthetic examples for demonstrating hotspot analytics. These are not real complaints.
SAMPLE_DATA = [
    ["2026-11-03", "Workplace", "Morning", "Verbal harassment", "Medium", "Normal"],
    ["2026-11-04", "Bus stop / transport", "Evening", "Unsafe commute", "High", "Urgent"],
    ["2026-11-06", "School / college", "Afternoon", "Bullying", "Low", "Normal"],
    ["2026-11-08", "Street / market", "Night", "Verbal harassment", "High", "Urgent"],
    ["2026-11-10", "Bus stop / transport", "Night", "Unsafe commute", "High", "Urgent"],
    ["2026-11-12", "Hostel / PG", "Morning", "Inappropriate behaviour", "Medium", "Normal"],
    ["2026-11-15", "School / college", "Evening", "Unsafe commute", "Medium", "Normal"],
    ["2026-11-18", "Online", "Night", "Bullying", "High", "Urgent"],
    ["2026-11-21", "Street / market", "Afternoon", "Verbal harassment", "Low", "Normal"],
    ["2026-11-24", "Bus stop / transport", "Night", "Unsafe commute", "High", "Urgent"],
]
SAMPLE_COLUMNS = ["Date", "Area", "Time of day", "Type", "Severity", "Urgency"]

def classify_demo(text):
    """Simple keyword safety net for demonstration; not a trained AI model."""
    t = (text or "").lower()
    urgent = [
        "followed me", "threatened", "threat", "hit me", "hurt me",
        "touching", "assault", "unsafe right now", "waiting outside",
        "stalking", "rape", "bad touch", "following me", "locked me", "धमकी", "पीछा", "छेड़छाड़", "अभी खतरा",
    ]
    high = [
        "harass", "blackmail", "force", "abuse", "stalk", "morphed", "leaked",
        "छेड़छाड़", "उत्पीड़न", "डराया",
    ]
    medium = ["comment", "remarks", "shout", "bully", "insult", "message"]
    if any(word in t for word in urgent):
        return "High", "Urgent", "A possible immediate safety concern was detected. Seek prompt human review."
    if any(word in t for word in high):
        return "High", "Priority", "A potentially serious concern was detected. Arrange timely human review."
    if any(word in t for word in medium):
        return "Medium", "Normal", "Please offer support and arrange human review."
    return "Low", "Normal", "No urgent keyword was detected. This does not mean the report is unimportant."

st.sidebar.title("🛡️ SakhiShield AI")
lang = st.sidebar.selectbox(
    "🌐 Language / भाषा",
    list(LANGUAGES),
    format_func=lambda name: LANGUAGES[name] if name == "English" else f"{LANGUAGES[name]} ({name})",
    key="lang",
)
if lang in RTL_LANGUAGES:
    st.markdown("<style>.block-container {direction: rtl; text-align: right;}</style>", unsafe_allow_html=True)
st.sidebar.caption(t("tagline"))
PAGES = ["Home", "Sakhi Assistant", "Report an Incident", "Triage Demo",
         "Hotspot Dashboard", "Commute Guard", "About & Safety"]
page = st.sidebar.radio(t("Navigation"), PAGES, format_func=t, key="page")
st.sidebar.markdown("---")
st.sidebar.caption(t("demo_note"))

if page == "Home":
    st.markdown(
        '<div class="hero"><h1>🛡️ SakhiShield AI</h1>'
        '<p>A privacy-first AI safety and early-warning prototype for women and girls of all ages: at home, at school or college, at work and on the way.</p></div>',
        unsafe_allow_html=True,
    )
    st.write("The project brings together multilingual reporting support (22 Indian languages in the menu), incident triage, hotspot insights and an optional journey check-in.")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Core modules", "4")
    c2.metric("Illustrative records", "10")
    c3.metric("Session reports", len(st.session_state.reports))
    c4.metric("Live alerts", "Disabled")
    st.subheader("Project modules")
    left, right = st.columns(2)
    left.info("**1. Sakhi Assistant**\n\nGuided text support with a rights-information prompt. The menu offers 22 Indian languages; replies are in English and Hindi for now.")
    right.info("**2. AI Triage**\n\nA transparent keyword-based demonstration of type, severity and urgency review.")
    left.info("**3. Hotspot Analytics**\n\nCharts using illustrative synthetic records to show possible risk patterns.")
    right.info("**4. Commute Guard**\n\nA simulated opt-in check-in. GPS tracking and real SOS delivery are not connected.")
    st.markdown(
        '<div class="small-note"><b>Safety notice:</b> This is an academic prototype, not an emergency service. '
        'It does not submit complaints to anyone, contact a responder, track location, '
        'or provide legal advice. If you are in danger, call <b>112</b> now. Women Helpline: <b>181</b>. CHILDLINE (children and teens): <b>1098</b>.</div>',
        unsafe_allow_html=True,
    )

elif page == "Sakhi Assistant":
    st.title("💬 " + t("Sakhi Assistant"))
    language = lang

    # 1) Picture-first help: no typing or reading needed (use Listen to hear it)
    st.markdown("### " + t("tap"))
    ACTIONS = [("danger", "🚨"), ("follow", "👣"), ("home", "🏠"), ("online", "📱"), ("child", "🧒")]
    cols = st.columns(len(ACTIONS))
    for col, (name, icon) in zip(cols, ACTIONS):
        if col.button(icon + "  " + t("a_" + name), key="act_" + name):
            st.session_state.help_topic = name
    topic = st.session_state.get("help_topic")
    if topic:
        guidance = t("g_" + topic)
        shown_in = t_lang("g_" + topic)
        st.markdown('<div class="help-card">' + escape(guidance) + "</div>", unsafe_allow_html=True)
        listen_widget(guidance, shown_in, "listen_help")
        if shown_in != language:
            st.caption("This language is not ready yet, so the English text is shown.")
        elif language not in ("English", "Hindi", "Telugu", "Tamil", "Malayalam"):
            st.caption("Machine-translated, may contain mistakes. In an emergency call 112.")

    # 2) Talk or type to Sakhi (voice and text, in the chosen language)
    st.markdown("---")
    st.markdown("### " + t("talk"))
    st.caption("Do not enter names, phone numbers, addresses or other identifying details.")
    code = iso(language)

    # Reply engine: built-in rules (private) or an AI model (needs keys and the person's agreement)
    engine = "rules"
    ai_options = llm_api.available()
    if ai_options:
        engine = st.radio(
            "Reply engine", ["rules"] + ai_options, horizontal=True, key="engine",
            format_func=lambda e: "Built-in rules (private)" if e == "rules" else llm_api.PROVIDERS[e])
        if engine != "rules":
            st.warning("Your messages are sent to " + llm_api.PROVIDERS[engine] + " to write the replies. "
                       "Do not share names, phone numbers or addresses. If you are under 18, please ask a trusted adult first.")
            if st.checkbox("I understand and agree", key="ai_agree"):
                st.info("In danger? Call 112. Women Helpline: 181. CHILDLINE: 1098.")
            else:
                engine = "rules"
    else:
        st.caption("AI replies are switched off. Add your Claude or OpenAI key to .streamlit/secrets.toml to switch them on.")
    use_ai = engine != "rules"
    use_bhashini = bhashini.ready() and language not in ("English", "Hindi")
    if use_ai:
        st.caption("AI replies may contain mistakes and are weaker in smaller languages. In an emergency call 112.")
    elif use_bhashini:
        st.caption("Your voice and text are sent to the Bhashini language service for translation. "
                   "Replies are machine-translated and may contain mistakes. In an emergency call 112.")
    elif language not in ("English", "Hindi"):
        st.info("Chat in this language needs the Bhashini language service or an AI engine, which are not connected yet. Replies are in English for now.")

    spoken = None
    if use_bhashini:
        recording = st.audio_input(t("speak"), key="mic_%d" % st.session_state.mic_n)
        if recording is not None:
            with st.spinner("..."):
                spoken = bhashini.asr(recording.getvalue(), code)
            st.session_state.mic_n += 1
            if not spoken:
                st.warning("I could not understand the recording. Please try again, or type your message.")
    else:
        spoken = speech_input(LANG_CODES[language], key="stt", label=t("speak"))

    for n, (speaker, message, message_lang) in enumerate(st.session_state.chat):
        with st.chat_message("assistant" if speaker == "Sakhi" else "user"):
            st.write(message)
            if speaker == "Sakhi":
                listen_widget(message, message_lang, "listen_%d" % n)
    note = st.session_state.pop("ai_note", None)
    if note:
        st.caption(note)

    prompt = st.chat_input("Type a message / अपना संदेश लिखें…") or spoken
    if prompt:
        brain_language = "Hindi" if language == "Hindi" else "English"
        english_prompt = prompt
        if use_bhashini:
            english_prompt = bhashini.translate(prompt, code, "en") or prompt
        st.session_state.chat.append(("You", prompt, language))
        st.session_state.chat_en.append(("You", english_prompt))

        answer, shown, shown_lang = None, None, None
        if use_ai:
            risk = llm_api.risk_of(prompt + " " + english_prompt)       # fixed safety rules run first
            turns = [("assistant" if who == "Sakhi" else "user", text)
                     for who, text, _lang in st.session_state.chat]
            with st.spinner("..."):
                ai_text = llm_api.reply(engine, turns, language, risk, prompt + " " + english_prompt)
            if ai_text:
                answer, shown, shown_lang = ai_text, ai_text, language
            else:
                st.session_state.ai_note = "The AI engine did not answer, so the built-in rules replied."
        if answer is None:        # built-in rules (also the safety net if the AI is unavailable)
            answer = sakhi_reply(st.session_state.chat_en, brain_language)
            shown, shown_lang = answer, brain_language
            if use_bhashini:
                translated = bhashini.translate(answer, "en", code)
                if translated:
                    shown, shown_lang = translated, language
        st.session_state.chat_en.append(("Sakhi", answer))
        st.session_state.chat.append(("Sakhi", shown, shown_lang))
        st.rerun()
    if st.button("Clear conversation"):
        st.session_state.chat = [("Sakhi", GREETING, "English")]
        st.session_state.chat_en = [("Sakhi", GREETING)]
        st.rerun()
    st.caption("Replies come from fixed demonstration rules, or from an AI engine if you switch one on. Neither gives legal advice.")
    for key, label in (("bhashini_error", "Bhashini"), ("llm_error", "AI engine")):
        if st.session_state.get(key):
            with st.expander("Technical note: " + label + " (for the developer)"):
                st.code(st.session_state[key])

elif page == "Report an Incident":
    st.title("📝 Incident Report – Demonstration")
    st.warning("Demo storage only: the report stays in this Streamlit session and is not delivered to anyone (school, college, employer, police or helpline).")
    with st.form("incident_form", clear_on_submit=True):
        incident_date = st.date_input("Date of incident", value=date.today())
        area = st.selectbox("Location / area", [
            "Home / neighbourhood", "School / college", "Workplace", "Hostel / PG",
            "Bus stop / transport", "Street / market", "Online", "Other / Prefer not to say"
        ])
        time_of_day = st.selectbox("Time of day", ["Morning", "Afternoon", "Evening", "Night", "Prefer not to say"])
        incident_type = st.selectbox("Type of concern", [
            "Verbal harassment", "Inappropriate behaviour", "Bullying", "Online harassment",
            "Unsafe commute", "Stalking or being followed", "Threat or intimidation", "Other / Prefer not to say"
        ])
        description = st.text_area(
            "What happened? (Do not include names or identifying details.)",
            height=150,
            max_chars=2000,
        )
        consent = st.checkbox("I understand this is a classroom/demo form and does not send a real complaint.")
        submitted = st.form_submit_button("Analyse and save in this session")
    if submitted:
        if not description.strip():
            st.error("Please add a brief description, or use the Sakhi Assistant for general information.")
        elif not consent:
            st.error("Please confirm that you understand the demo limitations before submitting.")
        else:
            severity, urgency, note = classify_demo(description)
            record = {
                "Date": str(incident_date), "Area": area, "Time of day": time_of_day,
                "Type": incident_type, "Severity": severity, "Urgency": urgency,
                "Description": description.strip(), "Created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            st.session_state.reports.append(record)
            st.success("Demo report added to this session.")
            st.write(f"**Demo triage:** {severity} severity • {urgency} urgency")
            st.info(note)
            st.write("**Next step in a real deployment:** a trained human responder (such as a counsellor, helpline or committee) would review the case through an approved, secure process.")

    if st.session_state.reports:
        st.subheader("Reports in this session")
        safe_view = pd.DataFrame([
            {k: v for k, v in r.items() if k not in ["Description", "Created"]}
            for r in st.session_state.reports
        ])
        st.dataframe(safe_view, width="stretch", hide_index=True)
        if st.button("Clear session reports"):
            st.session_state.reports = []
            st.rerun()

elif page == "Triage Demo":
    st.title("🧭 AI Triage – Demonstration")
    st.write("Enter a fictional example to see how a simple keyword safety net assigns a review priority.")
    example = st.selectbox("Try an example", [
        "Choose an example…",
        "Someone keeps making insulting comments about me in front of others.",
        "Someone threatened me and is waiting outside my hostel gate.",
        "I feel uncomfortable about messages from someone I met online.",
        "I am worried about travelling alone after evening classes.",
    ])
    custom = st.text_area("Or enter a fictional example (no real names or personal details)", value="" if example == "Choose an example…" else example)
    if st.button("Run demo triage"):
        if not custom.strip():
            st.error("Enter a fictional example first.")
        else:
            severity, urgency, explanation = classify_demo(custom)
            x, y = st.columns(2)
            x.metric("Demo severity", severity)
            y.metric("Demo urgency", urgency)
            st.info(explanation)
    st.caption("This is a keyword-based rule demonstration, not the trained TF-IDF / Logistic Regression model described in the project plan. It may miss urgent cases or flag ordinary wording. Human review is mandatory.")

elif page == "Hotspot Dashboard":
    st.title("📊 Hotspot & Early-Warning Dashboard")
    st.write("Illustrative synthetic data only. It does not represent real places or real people.")
    df = pd.DataFrame(SAMPLE_DATA, columns=SAMPLE_COLUMNS)
    if st.session_state.reports:
        session_df = pd.DataFrame([
            {k: r[k] for k in SAMPLE_COLUMNS}
            for r in st.session_state.reports
        ])
        df = pd.concat([df, session_df], ignore_index=True)
    m1, m2, m3 = st.columns(3)
    m1.metric("Illustrative + session records", len(df))
    m2.metric("High severity", int((df["Severity"] == "High").sum()))
    m3.metric("Urgent", int((df["Urgency"] == "Urgent").sum()))
    st.subheader("Reports by area")
    area_counts = df["Area"].value_counts().rename_axis("Area").reset_index(name="Reports")
    st.bar_chart(area_counts, x="Area", y="Reports")
    st.subheader("Reports by time of day")
    time_counts = df["Time of day"].value_counts().rename_axis("Time of day").reset_index(name="Reports")
    st.bar_chart(time_counts, x="Time of day", y="Reports")
    st.subheader("Severity by area")
    pivot = pd.crosstab(df["Area"], df["Severity"])
    st.dataframe(pivot, width="stretch")
    st.subheader("Suggested preventive review")
    top_area = area_counts.iloc[0]["Area"] if not area_counts.empty else "Not available"
    st.write(f"- Review conditions and support measures in **{top_area}**, the area with the most records in this illustrative dataset.")
    st.write("- Check lighting, safe access, transport timings and availability of trained support.")
    st.write("- Discuss patterns with a trusted authority (school, college, workplace committee or local safety group); do not identify or blame individuals.")
    st.caption("These charts are descriptive demonstrations, not validated hotspot or anomaly-detection models.")

elif page == "Commute Guard":
    st.title("🚶 Commute Guard – Opt-in Simulation")
    st.write("A mock check-in flow for any journey: college, work, market or home.")
    st.warning("No GPS, route monitoring, trusted-contact messaging or SOS connection is enabled in this prototype.")
    opted = st.checkbox("I understand this is a simulation and want to try the demo check-in.", value=st.session_state.commute)
    st.session_state.commute = opted
    if opted:
        st.success("Demo check-in is active in this browser session.")
        expected = st.time_input("Expected arrival time", value=datetime.strptime("20:30", "%H:%M").time())
        contact = st.text_input("Trusted contact label (optional; do not enter a phone number)", placeholder="For example: Family member")
        st.write(f"Expected arrival: **{expected.strftime('%I:%M %p')}**")
        if st.button("Simulate safe arrival"):
            st.success("Demo status: Safe arrival confirmed. No message was sent.")
        if st.button("Simulate missed check-in"):
            st.error("Demo status: Check-in missed. In a real deployment, the system would follow a consent-based escalation plan. No alert was sent.")
    else:
        st.info("Opt in above to explore the simulated check-in.")

elif page == "About & Safety":
    st.title("ℹ️ About SakhiShield AI")
    st.write("**Project theme:** Safety of women and girls, and sustainable development (SDGs 5, 8, 9, 11 and 16).")
    st.write("**Intended users:** Women and girls of all ages, including children and teenagers; secondary users include parents and guardians, teachers, counsellors, helpline and NGO staff, workplace committees and safety managers.")
    st.subheader("Responsible AI principles")
    st.markdown("""
    - Anonymity by default and informed consent.
    - Collect the minimum information needed.
    - No facial recognition or covert surveillance.
    - AI supports people; it does not decide guilt or make legal findings.
    - High-risk and uncertain cases require human review.
    - Synthetic data only in this classroom prototype.
    - Extra care for children and teenagers: simple language, no identifying details, and a trusted adult or CHILDLINE (1098) involved in any real deployment.
    """)
    st.subheader("What is not implemented yet")
    st.markdown("""
    - Verified legal-content database (POSH, POCSO, domestic violence and other laws) with retrieval (RAG).
    - Connected LLM, speech-to-text, text-to-speech or translation service.
    - Trained multilingual classifier and formal macro-F1 / high-risk recall evaluation.
    - Encrypted database, role-based access, audit log or secure case-status tracker.
    - Live human alerts, GPS route monitoring or SOS delivery.
    - Testing with volunteers, counsellors and NGOs (with guardian consent for minors), and ethics review.
    """)
    st.info("For a real deployment, obtain faculty, privacy/ethics and legal review; use secure infrastructure; test with informed consent; and establish a reliable human response process before accepting real reports.")

st.sidebar.markdown("---")
st.sidebar.caption("SakhiShield AI • Academic MVP • Synthetic/demo data")
