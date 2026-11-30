"""Voice helpers for SakhiShield AI (no API key needed).

- speak_button(): a big "Listen" button that reads text aloud with the voices
  installed on the person's device (works best on Android phones and Chrome/Edge).
- speech_input(): a microphone button that turns speech into text using the
  browser's own speech recognition (needs: pip install streamlit-mic-recorder).

Later, Bhashini (speech-to-text, translation, text-to-speech) can replace both
so that all 22 languages work. Audio is processed by the browser vendor's
service, so tell users about this and get consent before any real use.
"""
import json

import streamlit as st
import streamlit.components.v1 as components

_SPEAK_HTML = """
<div style="font-family: sans-serif;">
  <button id="b" style="font-size:20px; padding:10px 20px; border-radius:14px;
          border:2px solid #a84478; background:#ffffff; color:#67264f; cursor:pointer;">
    🔊 <span id="l"></span>
  </button>
  <span id="m" style="font-size:14px; color:#8a2c2c; margin-left:10px;"></span>
</div>
<script>
  const P = __PAYLOAD__;
  document.getElementById("l").textContent = P.label;
  speechSynthesis.getVoices();  // start loading the device voices
  function pickVoice() {
    const voices = speechSynthesis.getVoices();
    const want = P.lang.toLowerCase();
    const base = want.split("-")[0];
    return voices.find(v => v.lang.replace("_", "-").toLowerCase() === want)
        || voices.find(v => v.lang.toLowerCase().startsWith(base));
  }
  document.getElementById("b").onclick = () => {
    speechSynthesis.cancel();
    const voice = pickVoice();
    if (!voice) {
      document.getElementById("m").textContent = P.missing;
      return;
    }
    document.getElementById("m").textContent = "";
    const u = new SpeechSynthesisUtterance(P.text);
    u.lang = P.lang;
    u.voice = voice;
    u.rate = 0.9;
    speechSynthesis.speak(u);
  };
</script>
"""


def speak_button(text, lang_code, label="Listen"):
    """Show a Listen button that reads `text` aloud in `lang_code` (e.g. 'te-IN')."""
    payload = json.dumps(
        {
            "text": text,
            "lang": lang_code,
            "label": label,
            "missing": "No voice for this language on this device.",
        },
        ensure_ascii=False,
    )
    payload = payload.replace("</", "<\\/")  # keep text from closing the script tag
    components.html(_SPEAK_HTML.replace("__PAYLOAD__", payload), height=64)


def speech_input(lang_code, key, label="Speak"):
    """Microphone button. Returns the spoken text once, or None."""
    try:
        from streamlit_mic_recorder import speech_to_text
    except ImportError:
        st.caption("To switch on the microphone, run:  python -m pip install streamlit-mic-recorder")
        return None
    try:
        return speech_to_text(
            language=lang_code,
            start_prompt="🎤 " + label,
            stop_prompt="⏹",
            just_once=True,
            key=key,
        )
    except Exception:
        st.caption("Microphone input is not available in this browser.")
        return None
