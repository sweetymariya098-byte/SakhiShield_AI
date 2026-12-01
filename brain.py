"""Sakhi's conversation brain (rules, not an AI model).

It reads the whole chat, notices WHAT happened (topic), WHERE and WHEN, and
answers with care, practical steps and ONE next question, so replies do not repeat.
Written for English and Hindi. Later, Bhashini can translate any language to
English and back, so this same brain can serve all 22 languages.

Not legal or medical advice. Check every helpline number before real use.
"""
import difflib
import re

# index 0 = English, index 1 = Hindi
# ---------------------------------------------------------------- keywords
SELF_HARM_WORDS = ["suicide", "kill myself", "want to die", "end my life", "hurt myself",
                   "no reason to live", "आत्महत्या", "मर जाना चाहती", "जान दे", "खुद को नुकसान"]
URGENT_WORDS = ["right now", "kill me", "threaten", "threat", "locked me", "raped", "rape",
                "hit me", "beating me", "beats me", "not safe", "in danger", "waiting outside",
                "bleeding", "help me", "अभी खतरा", "जान से", "धमकी", "बचाओ", "मार रहा",
                "खतरे में", "बंद कर"]
RIGHTS_WORDS = ["posh", "pocso", "law", "legal", "rights", "committee", "कानून", "अधिकार", "समिति"]
ADVICE_WORDS = ["what should i do", "what can i do", "what do i do", "next step", "advice",
                "क्या करूँ", "क्या करूं", "सलाह", "आगे क्या"]
REPORT_WORDS = ["report", "complaint", "file a", "save this", "रिपोर्ट", "शिकायत"]
THANKS_WORDS = ["thanks", "thank you", "thankyou", "धन्यवाद", "शुक्रिया"]
GREET_TOKENS = {"hi", "hii", "hello", "hey", "hlo", "namaste", "hai"}
GREET_HI = ["नमस्ते", "हैलो", "हाय"]
YES = {"yes", "yeah", "yep", "ok", "okay", "haan", "ha", "हाँ", "हां", "जी"}
NO = {"no", "nope", "nahi", "नहीं"}
CHILD_WORDS = ["i am a child", "my school", "i am in class", "9th", "10th", "8th", "7th",
               "मैं बच्चा", "मैं बच्ची", "स्कूल में"]
TIME_WORDS = ["today", "yesterday", "last night", "this morning", "this evening", "tonight",
              "last week", "days ago", "every day", "daily", "ago", "आज", "कल", "रात", "सुबह", "शाम"]
SAFE_WORDS = ["i am safe", "i'm safe", "safe now", "safe right now", "सुरक्षित हूँ", "सुरक्षित हूं"]

# Order matters: more specific first, general feelings last.
TOPIC_WORDS = [
    ("touching", ["touching", "touched", "touches", "grope", "groped", "pressed against", "brushed against",
                  "molest", "छू", "छेड़छाड़", "गलत जगह"]),
    ("following", ["followed me", "following me", "follows me", "follow me", "stalk", "पीछा"]),
    ("home", ["husband", "in-laws", "in laws", "at home", "dowry", "beats me", "beating me",
              "hits me", "domestic", "पति", "ससुराल", "दहेज", "घर में"]),
    ("online", ["online", "instagram", "whatsapp", "facebook", "snapchat", "message", "screenshot",
                "fake account", "morphed", "leaked", "ऑनलाइन", "मैसेज", "व्हाट्सएप"]),
    ("staring", ["stare", "staring", "stared", "looking at me", "looks at me", "watching me",
                 "ogling", "घूर"]),
    ("comments", ["comment", "remark", "whistle", "tease", "teased", "teasing", "catcall", "shouted",
                  "insult", "bad words", "टिप्पणी", "फब्तियाँ", "गाली", "सीटी"]),
    ("bullying", ["bully", "bullied", "bullying", "ragging", "ragged", "body shaming",
                  "laughed at me", "mocked", "चिढ़ा", "धमका", "रैगिंग"]),
    ("fear", ["scared", "afraid", "fear", "anxious", "worried", "uncomfortable", "unsafe",
              "nervous", "crying", "helpless", "डर", "घबरा", "असहज", "चिंता"]),
]
SEVERE_TOPICS = {"following", "touching", "home", "online"}

PLACE_WORDS = [
    ("transport", ["bus", "conductor", "driver", "auto", "cab", "taxi", "train", "metro",
                   "station", "uber", "ola", "बस", "ट्रेन", "ऑटो"]),
    ("school", ["school", "college", "class", "classmate", "teacher", "hostel", "campus", "tuition",
                "university", "स्कूल", "कॉलेज", "टीचर", "हॉस्टल"]),
    ("work", ["office", "workplace", "boss", "manager", "colleague", "supervisor", "factory",
              "at work", "ऑफिस", "दफ्तर", "मालिक"]),
    ("street", ["street", "road", "market", "shop", "lane", "park", "footpath",
                "सड़क", "बाज़ार", "बाजार", "गली"]),
]

# ---------------------------------------------------------------- texts (English, Hindi)
ACK = {
    "staring": ("I am sorry this happened. Being stared at again and again is not okay, and it is not your fault. Feeling uncomfortable is a valid reaction.",
                "मुझे खेद है कि आपके साथ ऐसा हुआ। बार-बार घूरा जाना ठीक नहीं है, और इसमें आपकी कोई गलती नहीं है। असहज महसूस करना स्वाभाविक है।"),
    "following": ("I am sorry. Being followed is frightening, and you are right to take it seriously. If it is happening now, go to a place with people, like a shop or bus stop, and call 112 or someone you trust.",
                  "मुझे खेद है। पीछा किया जाना डरावना होता है, और आप इसे गंभीरता से ले रही हैं, यह सही है। अगर यह अभी हो रहा है, तो दुकान या बस स्टॉप जैसी लोगों वाली जगह जाएँ और 112 पर या किसी भरोसेमंद व्यक्ति को कॉल करें।"),
    "touching": ("I am so sorry. Unwanted touching is never your fault, and you did nothing to deserve it. Your safety comes first.",
                 "मुझे बहुत खेद है। बिना मर्ज़ी के छूना कभी आपकी गलती नहीं होती, और आपने ऐसा कुछ नहीं किया जिसके कारण यह हुआ। आपकी सुरक्षा सबसे पहले है।"),
    "comments": ("I am sorry you had to hear that. Comments like that are harassment, and you do not have to put up with them.",
                 "मुझे खेद है कि आपको यह सुनना पड़ा। ऐसी टिप्पणियाँ उत्पीड़न हैं, और आपको इन्हें सहने की ज़रूरत नहीं है।"),
    "online": ("I am sorry this is happening online. It is not your fault. Please do not reply, do not delete anything, take screenshots with dates, and block the person.",
               "मुझे खेद है कि यह ऑनलाइन हो रहा है। इसमें आपकी गलती नहीं है। कृपया जवाब न दें, कुछ भी डिलीट न करें, तारीख के साथ स्क्रीनशॉट रखें और उस व्यक्ति को ब्लॉक करें।"),
    "home": ("I am sorry you are going through this. You are not alone, and it is not your fault. You deserve to be safe in your own home.",
             "मुझे खेद है कि आप यह सह रही हैं। आप अकेली नहीं हैं, और इसमें आपकी गलती नहीं है। आप अपने घर में सुरक्षित रहने की हकदार हैं।"),
    "bullying": ("I am sorry. Bullying hurts, and it is not your fault. You deserve to be treated with respect.",
                 "मुझे खेद है। धमकाना या चिढ़ाना दर्द देता है, और इसमें आपकी गलती नहीं है। आप सम्मान की हकदार हैं।"),
    "fear": ("Thank you for telling me how you feel. Feeling scared or uncomfortable after something like this is understandable. You are not overreacting.",
             "अपनी भावनाएँ बताने के लिए धन्यवाद। ऐसी घटना के बाद डर या असहजता महसूस होना स्वाभाविक है। आप ज़रूरत से ज़्यादा प्रतिक्रिया नहीं दे रहीं।"),
}
PLACE_TIP = {
    "transport": ("On public transport it can help to sit near other women or the driver, and to note the vehicle number and the time. You can report it to the transport department or the police.",
                  "सार्वजनिक वाहन में दूसरी महिलाओं या चालक के पास बैठना और वाहन का नंबर व समय नोट करना मददगार हो सकता है। आप परिवहन विभाग या पुलिस को शिकायत कर सकती हैं।"),
    "school": ("At school or college you can tell a teacher, counsellor or principal you trust. Most institutions have a counsellor or a committee for complaints.",
               "स्कूल या कॉलेज में आप किसी भरोसेमंद शिक्षक, काउंसलर या प्रिंसिपल को बता सकती हैं। ज़्यादातर संस्थानों में शिकायत के लिए काउंसलर या समिति होती है।"),
    "work": ("At work you can approach the Internal Committee under the POSH Act, if your workplace has one, or a senior you trust.",
             "काम की जगह पर आप POSH कानून के तहत बनी आंतरिक समिति (यदि हो) या किसी भरोसेमंद वरिष्ठ से संपर्क कर सकती हैं।"),
    "street": ("If you are outside, stay in a lit place with people, and call 112 if you feel unsafe.",
               "अगर आप बाहर हैं, तो रोशनी और लोगों वाली जगह पर रहें, और असुरक्षित लगे तो 112 पर कॉल करें।"),
}
Q_SAFE = ("Are you safe right now?", "क्या आप अभी सुरक्षित हैं?")
Q_PLACE = ("Where did this happen, for example on a bus, at school or college, at home, at work or online?",
           "यह कहाँ हुआ, जैसे बस में, स्कूल या कॉलेज में, घर पर, काम पर या ऑनलाइन?")
Q_TIME = ("When did it happen? For example today, yesterday, or it has been happening for some time.",
          "यह कब हुआ? जैसे आज, कल, या कुछ समय से हो रहा है।")
Q_REPORT = ("Thank you, that helps. If you wish, you can save this as an incident report (demo only) on the Report an Incident page, or I can tell you what you can do next. What would you like?",
            "धन्यवाद, इससे मदद मिलती है। चाहें तो इसे 'घटना की रिपोर्ट करें' पेज पर रिपोर्ट के रूप में सहेज सकती हैं (केवल डेमो), या मैं बता सकती हूँ कि आगे क्या किया जा सकता है। आप क्या चाहेंगी?")
MORE = ("Thank you for telling me more.", "और बताने के लिए धन्यवाद।")
GLAD_SAFE = ("I am glad you are safe for now. If anything changes, call 112.",
             "मुझे खुशी है कि आप अभी सुरक्षित हैं। कुछ भी बदले तो 112 पर कॉल करें।")
URGENT = ("I am worried about your safety. If you are in danger right now, move to a place with people and call 112 now. You can also call the Women Helpline 181, or CHILDLINE 1098 if you are under 18. This demo cannot send an alert for you. Are you safe right now?",
          "मुझे आपकी सुरक्षा की चिंता है। अगर आप अभी खतरे में हैं, तो लोगों वाली जगह जाएँ और तुरंत 112 पर कॉल करें। आप महिला हेल्पलाइन 181 पर, या 18 वर्ष से कम हों तो चाइल्डलाइन 1098 पर भी कॉल कर सकती हैं। यह डेमो आपके लिए अलर्ट नहीं भेज सकता। क्या आप अभी सुरक्षित हैं?")
SELF_HARM = ("I am really sorry you are in so much pain. You matter, and you do not have to face this alone. Please talk to someone you trust right now, or call Tele-MANAS on 14416 (free, 24 hours). If you are in immediate danger, call 112.",
             "मुझे बहुत खेद है कि आप इतने दर्द में हैं। आप मायने रखती हैं, और आपको अकेले इसका सामना नहीं करना है। कृपया अभी किसी भरोसेमंद व्यक्ति से बात करें, या टेली-मानस 14416 पर कॉल करें (मुफ़्त, 24 घंटे)। अगर आप तुरंत खतरे में हैं तो 112 पर कॉल करें।")
RIGHTS = ("In India, different laws cover different situations: the POSH Act covers sexual harassment at the workplace, POCSO covers sexual offences against children under 18, and the Domestic Violence Act covers violence at home. Helplines: 112 (emergency), 181 (Women Helpline), 1098 (CHILDLINE). I can help organise information, but this is not legal advice.",
          "भारत में अलग-अलग स्थितियों के लिए अलग कानून हैं: POSH कानून कार्यस्थल पर यौन उत्पीड़न के लिए, POCSO कानून 18 वर्ष से कम बच्चों के विरुद्ध यौन अपराधों के लिए, और घरेलू हिंसा से महिलाओं का संरक्षण अधिनियम घर में हिंसा के लिए है। मदद: 112 (आपातकाल), 181 (महिला हेल्पलाइन), 1098 (चाइल्डलाइन)। यह कानूनी सलाह नहीं है।")
STEPS = ("Here are some things that can help: (1) Move to a safe place with people. (2) Tell someone you trust. (3) Write down what happened, when and where, without names here. (4) Call 181 for advice, or 112 in an emergency. You decide what to do next, and I am here with you.",
         "कुछ बातें जो मदद कर सकती हैं: (1) लोगों वाली सुरक्षित जगह जाएँ। (2) किसी भरोसेमंद व्यक्ति को बताएँ। (3) क्या, कब और कहाँ हुआ, यह लिख लें (यहाँ नाम न लिखें)। (4) सलाह के लिए 181 पर, या आपात स्थिति में 112 पर कॉल करें। आगे क्या करना है, यह आप तय करेंगी, और मैं आपके साथ हूँ।")
REPORT = ("You can save what happened on the Report an Incident page in the left menu. It is a demo, so it is not sent to anyone. In real life you can also report to the police or call 181.",
          "आप बाईं ओर के मेनू में 'घटना की रिपोर्ट करें' पेज पर इसे सहेज सकती हैं। यह डेमो है, इसलिए यह किसी को नहीं भेजा जाता। असल जीवन में आप पुलिस को भी बता सकती हैं या 181 पर कॉल कर सकती हैं।")
CLOSING = ("I am here with you. Is there anything else you would like to tell me? You can also tap a picture above, or open Report an Incident in the left menu.",
           "मैं आपके साथ हूँ। क्या आप कुछ और बताना चाहेंगी? आप ऊपर की किसी तस्वीर को भी दबा सकती हैं, या बाईं ओर के मेनू से 'घटना की रिपोर्ट करें' खोल सकती हैं।")
THANKS = ("You are welcome. I am here whenever you want to talk. Remember: 112 for emergencies, 181 Women Helpline, 1098 CHILDLINE.",
          "आपका स्वागत है। जब भी बात करना चाहें, मैं यहाँ हूँ। याद रखें: आपात स्थिति के लिए 112, महिला हेल्पलाइन 181, चाइल्डलाइन 1098।")
GREET = ("Hello. I am Sakhi. I am here to listen without judgement. You can tell me what is worrying you in your own words, or tap one of the pictures above. Please leave out names and other identifying details.",
         "नमस्ते। मैं सखी हूँ। मैं बिना निर्णय किए आपकी बात सुनने के लिए यहाँ हूँ। आप अपने शब्दों में बता सकती हैं कि क्या परेशान कर रहा है, या ऊपर की किसी तस्वीर को दबाएँ। कृपया नाम या पहचान की जानकारी न लिखें।")
FALLBACKS = [
    ("Thank you for telling me. I want to understand so I can help. Is this about being stared at or followed, unwanted touching, comments, messages online, trouble at home, or something else?",
     "बताने के लिए धन्यवाद। मैं समझना चाहती हूँ ताकि मदद कर सकूँ। क्या यह घूरने या पीछा करने, बिना मर्ज़ी छूने, टिप्पणियों, ऑनलाइन मैसेज, घर की परेशानी, या किसी और बारे में है?"),
    ("I am listening. Take your time. You can tell me what happened in a few words, and where it happened. You do not need to share names.",
     "मैं सुन रही हूँ। आराम से बताइए। कुछ शब्दों में बताइए कि क्या हुआ और कहाँ हुआ। नाम बताना ज़रूरी नहीं है।"),
    ("I am not sure I understood, and that is okay. You can tap one of the pictures above, or tell me in simple words what happened.",
     "मुझे शायद पूरी तरह समझ नहीं आया, और यह ठीक है। आप ऊपर की किसी तस्वीर को दबा सकती हैं, या सरल शब्दों में बता सकती हैं कि क्या हुआ।"),
]


# ---------------------------------------------------------------- helpers
def _has(text, words):
    """True if any word/phrase appears. English words must match whole words (plus s/es/ed/ing)."""
    for w in words:
        if w.isascii():
            if re.search(r"\b" + re.escape(w) + r"(?:s|es|ed|ing)?\b", text):
                return True
        elif w in text:
            return True
    # spelling mistakes: "yesturday" still counts as "yesterday"
    singles = [w for w in words if w.isascii() and " " not in w and len(w) >= 5]
    if singles:
        for token in re.findall(r"[a-z']+", text):
            if len(token) >= 6 and difflib.get_close_matches(token, singles, n=1, cutoff=0.88):
                return True
    return False


def _topic(text):
    for name, words in TOPIC_WORDS:
        if _has(text, words):
            return name
    return None


def _place(text):
    for name, words in PLACE_WORDS:
        if _has(text, words):
            return name
    return None


def _help_line(topic, child, i):
    if topic in ("following", "touching", "home"):
        en = "Call 112 in an emergency. The Women Helpline 181 can give you advice and support."
        hi = "आपात स्थिति में 112 पर कॉल करें। महिला हेल्पलाइन 181 सलाह और सहयोग दे सकती है।"
    elif topic == "online":
        en = "You can report online harassment to the cybercrime helpline 1930."
        hi = "ऑनलाइन उत्पीड़न की शिकायत आप साइबर अपराध हेल्पलाइन 1930 पर कर सकती हैं।"
    elif topic in ("staring", "comments", "bullying"):
        en = "The Women Helpline 181 can give you advice and support."
        hi = "महिला हेल्पलाइन 181 सलाह और सहयोग दे सकती है।"
    else:
        return ""
    if child:
        en += " If you are under 18, CHILDLINE 1098 is free and open at any time."
        hi += " अगर आप 18 वर्ष से कम हैं, तो चाइल्डलाइन 1098 मुफ़्त है और हर समय खुली है।"
    return (en, hi)[i]


def _next_question(topic, place, time_known, safe_asked, i):
    if topic in SEVERE_TOPICS and not safe_asked:
        return Q_SAFE[i]
    if not place:
        return Q_PLACE[i]
    if not time_known:
        return Q_TIME[i]
    return Q_REPORT[i]


# ---------------------------------------------------------------- main
def sakhi_reply(history, language="English"):
    """history: list of (speaker, text) with speaker 'You' or 'Sakhi'. The last item is the new message."""
    i = 1 if language == "Hindi" else 0
    answer = _reply(history, language)
    last_sakhi = next((m for s, m in reversed(history) if s == "Sakhi"), "")
    if answer.strip() == last_sakhi.strip():          # never send the same reply twice in a row
        answer = STEPS[i] + " " + REPORT[i]
        if answer.strip() == last_sakhi.strip():
            answer = FALLBACKS[len(history) % len(FALLBACKS)][i]
    return answer


def _reply(history, language="English"):
    i = 1 if language == "Hindi" else 0
    users = [m.lower().strip() for s, m in history if s == "You"]
    sakhi = [m for s, m in history if s == "Sakhi"]
    last = users[-1] if users else ""
    prev = sakhi[-1] if sakhi else ""
    everything = " ".join(users)
    said = " ".join(sakhi)
    tokens = set(re.findall(r"[a-z']+", last)) | {last}
    yes, no = bool(tokens & YES), bool(tokens & NO)
    child = _has(everything, CHILD_WORDS)
    asked_safe = Q_SAFE[0] in prev or Q_SAFE[1] in prev
    safe_asked_ever = Q_SAFE[0] in said or Q_SAFE[1] in said or _has(everything, SAFE_WORDS)
    asked_report = Q_REPORT[0] in prev or Q_REPORT[1] in prev
    asked_place = Q_PLACE[0] in said or Q_PLACE[1] in said
    asked_time = Q_TIME[0] in said or Q_TIME[1] in said

    if _has(last, SELF_HARM_WORDS):
        return SELF_HARM[i]
    if asked_safe and no:
        return URGENT[i]
    if _has(last, URGENT_WORDS):
        return URGENT[i]
    if _has(last, RIGHTS_WORDS):
        return RIGHTS[i]
    if _has(last, ADVICE_WORDS):
        return STEPS[i]
    if _has(last, REPORT_WORDS):
        return REPORT[i]
    if _has(last, THANKS_WORDS):
        return THANKS[i]
    if (len(last.split()) <= 3 and tokens & GREET_TOKENS) or (len(last.split()) <= 3 and _has(last, GREET_HI)):
        return GREET[i]

    topic = _topic(last)
    place_now = _place(last)
    place_all = _place(everything)
    time_known = _has(everything, TIME_WORDS) or asked_time   # asked once: do not ask again

    if asked_safe and yes:
        ctx = next((t for t in (_topic(u) for u in reversed(users[:-1])) if t), "fear")
        return GLAD_SAFE[i] + " " + _next_question(ctx, place_all or asked_place, time_known, True, i)

    if topic:
        first_time = ACK[topic][i] not in said
        if first_time:
            parts = [ACK[topic][i]]
            if place_all in PLACE_TIP:
                parts.append(PLACE_TIP[place_all][i])
            help_line = _help_line(topic, child, i)
            if help_line:
                parts.append(help_line)
        else:
            q = _next_question(topic, place_all or asked_place, time_known, safe_asked_ever, i)
            if q == Q_REPORT[i] and Q_REPORT[i] in said:
                return CLOSING[i] if STEPS[i] in said else STEPS[i] + " " + REPORT[i]
            parts = [] if q == Q_REPORT[i] else [MORE[i]]
            if place_now in PLACE_TIP:
                parts.append(PLACE_TIP[place_now][i])
        parts.append(_next_question(topic, place_all or asked_place, time_known, safe_asked_ever, i))
        return " ".join(parts)

    ctx = next((t for t in (_topic(u) for u in reversed(users[:-1])) if t), None)
    if ctx:
        q = _next_question(ctx, place_all or asked_place, time_known, safe_asked_ever, i)
        if q == Q_REPORT[i] and Q_REPORT[i] in said:      # already asked: act on it, do not ask again
            return CLOSING[i] if STEPS[i] in said else STEPS[i] + " " + REPORT[i]
        parts = [] if q == Q_REPORT[i] else [MORE[i]]
        if place_now in PLACE_TIP:
            parts.append(PLACE_TIP[place_now][i])
        parts.append(q)
        return " ".join(parts)

    return FALLBACKS[len(sakhi) % len(FALLBACKS)][i]
