import streamlit as st
import pandas as pd
from datetime import date, datetime
from html import escape
from languages import LANGUAGES, LANG_CODES, RTL_LANGUAGES, t, t_lang
from voice import speak_button, speech_input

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
if "chat" not in st.session_state:
    st.session_state.chat = [
        ("Sakhi", "Hello. I am here to listen without judgement. You decide what to share.")
    ]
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

def sakhi_response(message, language):
    msg = (message or "").lower()
    if language == "Hindi":
        if any(w in msg for w in ["खतरा", "धमकी", "पीछा", "अभी"]):
            return ("यदि आप अभी खतरे में हैं, तो सुरक्षित सार्वजनिक स्थान पर जाएँ और स्थानीय आपातकालीन सेवा "
                    "या भरोसेमंद व्यक्ति से तुरंत संपर्क करें। 112 (आपातकाल), 181 (महिला हेल्पलाइन) या 1098 (चाइल्डलाइन) पर कॉल करें। "
                    "यह शैक्षणिक डेमो कोई वास्तविक अलर्ट नहीं भेजता।")
        if any(w in msg for w in ["posh", "pocso", "कानून", "शिकायत", "अधिकार", "समिति"]):
            return ("भारत में अलग-अलग स्थितियों के लिए अलग कानून हैं: POSH कानून कार्यस्थल पर यौन उत्पीड़न के लिए, POCSO कानून 18 वर्ष से कम बच्चों के विरुद्ध यौन अपराधों के लिए, और घरेलू हिंसा से महिलाओं का संरक्षण अधिनियम घर में हिंसा के लिए है। "
                    "मदद: 112 (आपातकाल), 181 (महिला हेल्पलाइन), 1098 (चाइल्डलाइन)। यह कानूनी सलाह नहीं है।")
        return ("मैं आपकी बात बिना निर्णय किए सुनने के लिए यहाँ हूँ। क्या आप बताना चाहेंगी कि क्या हुआ, "
                "कब हुआ और कहाँ हुआ? नाम या पहचान बताना ज़रूरी नहीं है।")
    if any(w in msg for w in ["danger", "threat", "followed", "unsafe right now"]):
        return ("If you may be in immediate danger, move to a safer public place and contact local emergency "
                "services or someone you trust now: call 112 (emergency), 181 (Women Helpline) or 1098 (CHILDLINE). "
                "This demo cannot send an alert. Would you like to describe "
                "what happened for a human reviewer?")
    if any(w in msg for w in ["posh", "pocso", "law", "committee", "complaint", "rights"]):
        return ("In India, different laws cover different situations: the POSH Act covers sexual harassment at the workplace, "
                "POCSO covers sexual offences against children under 18, and the Domestic Violence Act covers violence at home. "
                "Helplines: 112 (emergency), 181 (Women Helpline), 1098 (CHILDLINE). I can help organise information, but this is not legal advice.")
    return ("I am here to listen without judgement. Share only what you feel comfortable sharing. "
            "What happened, when did it happen, and where did it happen? Please leave out names and "
            "identifying details.")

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
        speak_button(guidance, LANG_CODES[shown_in], label=t("listen"))
        if shown_in != language:
            st.caption("This language is not ready yet, so the English text is shown.")

    # 2) Talk or type to Sakhi
    st.markdown("---")
    st.markdown("### " + t("talk"))
    st.caption("Do not enter names, phone numbers, addresses or other identifying details.")
    reply_lang = "Hindi" if language == "Hindi" else "English"
    if language not in ("English", "Hindi"):
        st.info("Chat replies are in English and Hindi for now. The picture buttons and the Listen button work in more languages.")
    spoken = speech_input(LANG_CODES[language], key="stt", label=t("speak"))
    for speaker, message in st.session_state.chat:
        with st.chat_message("assistant" if speaker == "Sakhi" else "user"):
            st.write(message)
            if speaker == "Sakhi":
                speak_button(message, LANG_CODES[reply_lang], label=t("listen"))
    prompt = st.chat_input("Type a message / अपना संदेश लिखें…") or spoken
    if prompt:
        st.session_state.chat.append(("You", prompt))
        st.session_state.chat.append(("Sakhi", sakhi_response(prompt, reply_lang)))
        st.rerun()
    if st.button("Clear conversation"):
        st.session_state.chat = [
            ("Sakhi", "Hello. I am here to listen without judgement. You decide what to share.")
        ]
        st.rerun()
    st.caption("Responses are predefined demonstration guidance. No external AI model or POSH document retrieval is connected yet.")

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
