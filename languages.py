"""Language support for SakhiShield AI.

- LANGUAGES: the 22 scheduled languages of India (Eighth Schedule) plus English.
- TEXT: translated screen text. Anything missing falls back to English.
- Use t("key") in app.py instead of typing screen text directly.

IMPORTANT: have a native speaker check every translation before real use.
Safety text (SOS, helplines, rights) must never be machine-translated unchecked.
"""
import streamlit as st

# Name used in code -> name shown to the user (in its own script)
LANGUAGES = {
    "English": "English",
    "Assamese": "অসমীয়া",
    "Bengali": "বাংলা",
    "Bodo": "बर'",
    "Dogri": "डोगरी",
    "Gujarati": "ગુજરાતી",
    "Hindi": "हिन्दी",
    "Kannada": "ಕನ್ನಡ",
    "Kashmiri": "کٲشُر",
    "Konkani": "कोंकणी",
    "Maithili": "मैथिली",
    "Malayalam": "മലയാളം",
    "Manipuri": "ꯃꯩꯇꯩꯂꯣꯟ",
    "Marathi": "मराठी",
    "Nepali": "नेपाली",
    "Odia": "ଓଡ଼ିଆ",
    "Punjabi": "ਪੰਜਾਬੀ",
    "Sanskrit": "संस्कृतम्",
    "Santali": "ᱥᱟᱱᱛᱟᱲᱤ",
    "Sindhi": "سنڌي",
    "Tamil": "தமிழ்",
    "Telugu": "తెలుగు",
    "Urdu": "اردو",
}

# Written right-to-left (the page layout is flipped for these)
RTL_LANGUAGES = {"Urdu", "Sindhi", "Kashmiri"}

# Starter set: English, Hindi, Telugu, Tamil, Malayalam.
# To add a language, copy one block and translate the values (keep the keys).
TEXT = {
    "English": {
        "tagline": "Privacy-first academic prototype",
        "demo_note": "Demo only • Human decisions remain essential",
        "Navigation": "Navigation",
        "Home": "Home",
        "Sakhi Assistant": "Sakhi Assistant",
        "Report an Incident": "Report an Incident",
        "Triage Demo": "Triage Demo",
        "Hotspot Dashboard": "Hotspot Dashboard",
        "Commute Guard": "Commute Guard",
        "About & Safety": "About & Safety",
    },
    "Hindi": {
        "tagline": "गोपनीयता-प्रथम शैक्षणिक प्रोटोटाइप",
        "demo_note": "केवल डेमो • अंतिम निर्णय मनुष्य ही लें",
        "Navigation": "नेविगेशन",
        "Home": "होम",
        "Sakhi Assistant": "सखी सहायक",
        "Report an Incident": "घटना की रिपोर्ट करें",
        "Triage Demo": "ट्राइएज डेमो",
        "Hotspot Dashboard": "हॉटस्पॉट डैशबोर्ड",
        "Commute Guard": "यात्रा सुरक्षा",
        "About & Safety": "परिचय और सुरक्षा",
    },
    "Telugu": {
        "tagline": "గోప్యతకు ప్రాధాన్యమిచ్చే విద్యా ప్రోటోటైప్",
        "demo_note": "డెమో మాత్రమే • తుది నిర్ణయాలు మనుషులవే",
        "Navigation": "నావిగేషన్",
        "Home": "హోమ్",
        "Sakhi Assistant": "సఖి సహాయకురాలు",
        "Report an Incident": "సంఘటనను నివేదించండి",
        "Triage Demo": "ట్రయాజ్ డెమో",
        "Hotspot Dashboard": "హాట్‌స్పాట్ డ్యాష్‌బోర్డ్",
        "Commute Guard": "ప్రయాణ రక్షణ",
        "About & Safety": "గురించి & భద్రత",
    },
    "Tamil": {
        "tagline": "தனியுரிமைக்கு முன்னுரிமை தரும் கல்விசார் முன்மாதிரி",
        "demo_note": "டெமோ மட்டுமே • இறுதி முடிவுகள் மனிதர்களுடையவை",
        "Navigation": "வழிசெலுத்தல்",
        "Home": "முகப்பு",
        "Sakhi Assistant": "சகி உதவியாளர்",
        "Report an Incident": "சம்பவத்தைப் புகாரளிக்கவும்",
        "Triage Demo": "முன்னுரிமை மதிப்பீடு (டெமோ)",
        "Hotspot Dashboard": "ஹாட்ஸ்பாட் டாஷ்போர்டு",
        "Commute Guard": "பயணப் பாதுகாப்பு",
        "About & Safety": "பற்றி & பாதுகாப்பு",
    },
    "Malayalam": {
        "tagline": "സ്വകാര്യതയ്ക്ക് മുൻഗണന നൽകുന്ന അക്കാദമിക് പ്രോട്ടോടൈപ്പ്",
        "demo_note": "ഡെമോ മാത്രം • അന്തിമ തീരുമാനം മനുഷ്യരുടേതായിരിക്കണം",
        "Navigation": "നാവിഗേഷൻ",
        "Home": "ഹോം",
        "Sakhi Assistant": "സഖി അസിസ്റ്റന്റ്",
        "Report an Incident": "സംഭവം റിപ്പോർട്ട് ചെയ്യുക",
        "Triage Demo": "ട്രയേജ് ഡെമോ",
        "Hotspot Dashboard": "ഹോട്ട്സ്പോട്ട് ഡാഷ്ബോർഡ്",
        "Commute Guard": "യാത്രാ സുരക്ഷ",
        "About & Safety": "വിവരങ്ങളും സുരക്ഷയും",
    },
}


# Browser voice/recognition codes (BCP-47). A device may not have a voice for every one.
LANG_CODES = {
    "English": "en-IN", "Assamese": "as-IN", "Bengali": "bn-IN", "Bodo": "brx-IN",
    "Dogri": "doi-IN", "Gujarati": "gu-IN", "Hindi": "hi-IN", "Kannada": "kn-IN",
    "Kashmiri": "ks-IN", "Konkani": "kok-IN", "Maithili": "mai-IN", "Malayalam": "ml-IN",
    "Manipuri": "mni-IN", "Marathi": "mr-IN", "Nepali": "ne-NP", "Odia": "or-IN",
    "Punjabi": "pa-IN", "Sanskrit": "sa-IN", "Santali": "sat-IN", "Sindhi": "sd-IN",
    "Tamil": "ta-IN", "Telugu": "te-IN", "Urdu": "ur-IN",
}

# Picture-first help: button labels (a_*), short guidance (g_*) and a few screen words.
# Have a native speaker check every line before real use.
_QUICK_HELP = {
    "English": {
        "tap": "Tap a picture to get help",
        "listen": "Listen",
        "speak": "Speak",
        "talk": "Or talk to Sakhi",
        "a_danger": "I am in danger",
        "a_follow": "Someone is following me",
        "a_home": "Trouble at home",
        "a_online": "Trouble online",
        "a_child": "I am a child and need help",
        "g_danger": "Stay calm. Go to a place with people, like a shop or bus stop. Call 112 now.",
        "g_follow": "Walk to a lit place with people. Call 112 or someone you trust. Do not go straight home.",
        "g_home": "You are not alone. It is not your fault. Call the Women Helpline 181. If you are in danger now, call 112.",
        "g_online": "Do not reply. Keep screenshots. Tell someone you trust. You can call the cybercrime helpline 1930.",
        "g_child": "You can call CHILDLINE 1098 any time. It is free. Tell a trusted adult, like a teacher or a family member.",
    },
    "Hindi": {
        "tap": "मदद के लिए किसी तस्वीर को दबाएँ",
        "listen": "सुनें",
        "speak": "बोलें",
        "talk": "या सखी से बात करें",
        "a_danger": "मैं खतरे में हूँ",
        "a_follow": "कोई मेरा पीछा कर रहा है",
        "a_home": "घर में परेशानी",
        "a_online": "ऑनलाइन परेशानी",
        "a_child": "मैं बच्चा हूँ और मुझे मदद चाहिए",
        "g_danger": "शांत रहें। ऐसी जगह जाएँ जहाँ लोग हों, जैसे दुकान या बस स्टॉप। अभी 112 पर कॉल करें।",
        "g_follow": "रोशनी वाली, लोगों वाली जगह की ओर चलें। 112 पर या किसी भरोसेमंद व्यक्ति को कॉल करें। सीधे घर न जाएँ।",
        "g_home": "आप अकेली नहीं हैं। इसमें आपकी कोई गलती नहीं है। महिला हेल्पलाइन 181 पर कॉल करें। अगर अभी खतरा है तो 112 पर कॉल करें।",
        "g_online": "जवाब न दें। स्क्रीनशॉट सँभालकर रखें। किसी भरोसेमंद व्यक्ति को बताएँ। आप साइबर अपराध हेल्पलाइन 1930 पर कॉल कर सकती हैं।",
        "g_child": "आप किसी भी समय चाइल्डलाइन 1098 पर कॉल कर सकते हैं। यह मुफ़्त है। किसी भरोसेमंद बड़े को बताएँ, जैसे शिक्षक या परिवार का सदस्य।",
    },
    "Telugu": {
        "tap": "సహాయం కోసం ఒక బొమ్మను నొక్కండి",
        "listen": "వినండి",
        "speak": "మాట్లాడండి",
        "talk": "లేదా సఖితో మాట్లాడండి",
        "a_danger": "నేను ప్రమాదంలో ఉన్నాను",
        "a_follow": "ఎవరో నన్ను వెంబడిస్తున్నారు",
        "a_home": "ఇంట్లో సమస్య",
        "a_online": "ఆన్‌లైన్‌లో సమస్య",
        "a_child": "నేను చిన్నపిల్లను, నాకు సహాయం కావాలి",
        "g_danger": "ప్రశాంతంగా ఉండండి. దుకాణం లేదా బస్ స్టాప్ లాంటి ప్రజలు ఉన్న చోటికి వెళ్ళండి. ఇప్పుడే 112కు కాల్ చేయండి.",
        "g_follow": "వెలుతురు ఉన్న, ప్రజలు ఉన్న చోటికి నడవండి. 112కు లేదా మీరు నమ్మే వారికి కాల్ చేయండి. నేరుగా ఇంటికి వెళ్ళకండి.",
        "g_home": "మీరు ఒంటరి కాదు. ఇది మీ తప్పు కాదు. మహిళా హెల్ప్‌లైన్ 181కు కాల్ చేయండి. ఇప్పుడు ప్రమాదంలో ఉంటే 112కు కాల్ చేయండి.",
        "g_online": "సమాధానం ఇవ్వకండి. స్క్రీన్‌షాట్లు దాచుకోండి. మీరు నమ్మే వారికి చెప్పండి. సైబర్ క్రైమ్ హెల్ప్‌లైన్ 1930కు కాల్ చేయవచ్చు.",
        "g_child": "మీరు ఎప్పుడైనా చైల్డ్‌లైన్ 1098కు కాల్ చేయవచ్చు. ఇది ఉచితం. ఉపాధ్యాయులు లేదా కుటుంబ సభ్యులు లాంటి నమ్మకమైన పెద్దలకు చెప్పండి.",
    },
    "Tamil": {
        "tap": "உதவிக்கு ஒரு படத்தைத் தொடுங்கள்",
        "listen": "கேளுங்கள்",
        "speak": "பேசுங்கள்",
        "talk": "அல்லது சகியிடம் பேசுங்கள்",
        "a_danger": "நான் ஆபத்தில் இருக்கிறேன்",
        "a_follow": "யாரோ என்னைப் பின்தொடர்கிறார்கள்",
        "a_home": "வீட்டில் பிரச்சினை",
        "a_online": "இணையத்தில் பிரச்சினை",
        "a_child": "நான் ஒரு குழந்தை, எனக்கு உதவி வேண்டும்",
        "g_danger": "அமைதியாக இருங்கள். கடை அல்லது பேருந்து நிறுத்தம் போன்ற ஆட்கள் இருக்கும் இடத்துக்குச் செல்லுங்கள். இப்போதே 112-க்கு அழையுங்கள்.",
        "g_follow": "வெளிச்சமும் ஆட்களும் உள்ள இடத்துக்கு நடந்து செல்லுங்கள். 112-க்கு அல்லது நம்பிக்கையான ஒருவருக்கு அழையுங்கள். நேராக வீட்டுக்குப் போகாதீர்கள்.",
        "g_home": "நீங்கள் தனியாக இல்லை. இது உங்கள் தவறு அல்ல. பெண்கள் உதவி எண் 181-க்கு அழையுங்கள். இப்போது ஆபத்தில் இருந்தால் 112-க்கு அழையுங்கள்.",
        "g_online": "பதில் அனுப்ப வேண்டாம். ஸ்கிரீன்ஷாட்களைச் சேமித்து வையுங்கள். நம்பிக்கையான ஒருவரிடம் சொல்லுங்கள். சைபர் குற்ற உதவி எண் 1930-க்கு அழைக்கலாம்.",
        "g_child": "நீங்கள் எப்போது வேண்டுமானாலும் சைல்டுலைன் 1098-க்கு அழைக்கலாம். இது இலவசம். ஆசிரியர் அல்லது குடும்ப உறுப்பினர் போன்ற நம்பிக்கையான பெரியவரிடம் சொல்லுங்கள்.",
    },
    "Malayalam": {
        "tap": "സഹായത്തിനായി ഒരു ചിത്രത്തിൽ തൊടുക",
        "listen": "കേൾക്കുക",
        "speak": "സംസാരിക്കുക",
        "talk": "അല്ലെങ്കിൽ സഖിയോട് സംസാരിക്കുക",
        "a_danger": "ഞാൻ അപകടത്തിലാണ്",
        "a_follow": "ആരോ എന്നെ പിന്തുടരുന്നു",
        "a_home": "വീട്ടിൽ പ്രശ്നം",
        "a_online": "ഓൺലൈനിൽ പ്രശ്നം",
        "a_child": "ഞാൻ ഒരു കുട്ടിയാണ്, എനിക്ക് സഹായം വേണം",
        "g_danger": "ശാന്തരായിരിക്കുക. കടയോ ബസ് സ്റ്റോപ്പോ പോലെ ആളുകളുള്ള സ്ഥലത്തേക്ക് പോകുക. ഇപ്പോൾ തന്നെ 112-ലേക്ക് വിളിക്കുക.",
        "g_follow": "വെളിച്ചവും ആളുകളും ഉള്ള സ്ഥലത്തേക്ക് നടക്കുക. 112-ലേക്കോ വിശ്വസ്തരായ ആരെയെങ്കിലുമോ വിളിക്കുക. നേരെ വീട്ടിലേക്ക് പോകരുത്.",
        "g_home": "നിങ്ങൾ ഒറ്റയ്ക്കല്ല. ഇത് നിങ്ങളുടെ തെറ്റല്ല. വനിതാ ഹെൽപ്പ്‌ലൈൻ 181-ലേക്ക് വിളിക്കുക. ഇപ്പോൾ അപകടത്തിലാണെങ്കിൽ 112-ലേക്ക് വിളിക്കുക.",
        "g_online": "മറുപടി നൽകരുത്. സ്ക്രീൻഷോട്ടുകൾ സൂക്ഷിക്കുക. വിശ്വസ്തരായ ആരോടെങ്കിലും പറയുക. സൈബർ ക്രൈം ഹെൽപ്പ്‌ലൈൻ 1930-ലേക്ക് വിളിക്കാം.",
        "g_child": "നിങ്ങൾക്ക് എപ്പോൾ വേണമെങ്കിലും ചൈൽഡ്‌ലൈൻ 1098-ലേക്ക് വിളിക്കാം. ഇത് സൗജന്യമാണ്. അധ്യാപകരോ കുടുംബാംഗങ്ങളോ പോലുള്ള വിശ്വസ്തരായ മുതിർന്നവരോട് പറയുക.",
    },
}
for _name, _words in _QUICK_HELP.items():
    TEXT[_name].update(_words)


def iso(lang):
    """Short language code used by Bhashini, e.g. 'te' for Telugu."""
    return LANG_CODES[lang].split("-")[0]


def _auto_text(lang):
    """Machine translation of all English screen text into `lang` (needs Bhashini keys). {} if unavailable."""
    if lang == "English":
        return {}
    try:
        import bhashini_api
    except Exception:
        return {}
    return bhashini_api.ui_text(iso(lang), tuple(sorted(TEXT["English"].items())))


def t(key):
    """Text for `key` in the chosen language: checked translation first, then Bhashini, then English."""
    lang = st.session_state.get("lang", "English")
    text = TEXT.get(lang, {}).get(key)
    if text:
        return text
    return _auto_text(lang).get(key) or TEXT["English"].get(key, key)


def t_lang(key):
    """Name of the language in which t(key) is really shown (English if not translated)."""
    lang = st.session_state.get("lang", "English")
    if TEXT.get(lang, {}).get(key) or _auto_text(lang).get(key):
        return lang
    return "English"
