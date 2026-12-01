"""Bhashini (government language service) for SakhiShield AI.

Gives all 22 languages: translation, speech-to-text and text-to-speech.
Put your keys in  .streamlit/secrets.toml  (never in this file, never in a chat):

    [bhashini]
    user_id = "YOUR_USER_ID"
    ulca_api_key = "YOUR_ULCA_API_KEY"

If the keys are missing, or Bhashini is unreachable, every function returns
None / {} and the app keeps working in English (and Hindi).

Run  python bhashini_test.py  first to check that your keys and languages work.
Voice and text are sent to Bhashini's servers: tell users and get consent.
"""
import base64
import time

import requests
import streamlit as st

CONFIG_URL = "https://meity-auth.ulcacontrib.org/ulca/apis/v0/model/getModelsPipeline"
PIPELINE_ID = "64392f96daac500b55c543cd"
TIMEOUT = 25


def credentials():
    """(user_id, ulca_api_key) from .streamlit/secrets.toml, or None."""
    try:
        section = st.secrets["bhashini"]
        return section["user_id"], section["ulca_api_key"]
    except Exception:
        return None


def ready():
    return credentials() is not None


def _note(error):
    """Remember the last problem so it can be shown for debugging."""
    st.session_state["bhashini_error"] = type(error).__name__ + ": " + str(error)[:300]


@st.cache_data(ttl=3600, show_spinner=False)
def _pipeline_config(task, src, tgt, uid, key):
    """Ask Bhashini which model to use for this task and language."""
    language = {"sourceLanguage": src}
    if tgt:
        language["targetLanguage"] = tgt
    body = {
        "pipelineTasks": [{"taskType": task, "config": {"language": language}}],
        "pipelineRequestConfig": {"pipelineId": PIPELINE_ID},
    }
    reply = requests.post(
        CONFIG_URL,
        json=body,
        headers={"userID": uid, "ulcaApiKey": key, "Content-Type": "application/json"},
        timeout=TIMEOUT,
    )
    reply.raise_for_status()
    data = reply.json()
    endpoint = data["pipelineInferenceAPIEndPoint"]
    return {
        "url": endpoint["callbackUrl"],
        "header_name": endpoint["inferenceApiKey"]["name"],
        "header_value": endpoint["inferenceApiKey"]["value"],
        "service": data["pipelineResponseConfig"][0]["config"][0]["serviceId"],
    }


def _run(task, src, tgt, input_data, extra=None):
    uid, key = credentials()
    info = _pipeline_config(task, src, tgt, uid, key)
    config = {"language": {"sourceLanguage": src}, "serviceId": info["service"]}
    if tgt:
        config["language"]["targetLanguage"] = tgt
    config.update(extra or {})
    body = {"pipelineTasks": [{"taskType": task, "config": config}], "inputData": input_data}
    reply = requests.post(
        info["url"],
        json=body,
        headers={info["header_name"]: info["header_value"], "Content-Type": "application/json"},
        timeout=TIMEOUT,
    )
    reply.raise_for_status()
    return reply.json()["pipelineResponse"][0]


def translate_many(texts, src, tgt):
    """Translate a list of texts in one request. Raises on failure."""
    answer = _run("translation", src, tgt, {"input": [{"source": t} for t in texts]})
    return [item["target"] for item in answer["output"]]


def translate(text, src, tgt):
    """Translate text. Returns None if it did not work."""
    if not ready() or not (text or "").strip():
        return None
    if src == tgt:
        return text
    try:
        return translate_many([text], src, tgt)[0]
    except Exception as error:
        _note(error)
        return None


def asr(wav_bytes, lang):
    """Speech (WAV, 16 kHz) to text in `lang`. Returns None if it did not work."""
    if not ready():
        return None
    try:
        audio = base64.b64encode(wav_bytes).decode("ascii")
        answer = _run("asr", lang, None, {"audio": [{"audioContent": audio}]},
                      {"audioFormat": "wav", "samplingRate": 16000})
        return answer["output"][0]["source"].strip() or None
    except Exception as error:
        _note(error)
        return None


@st.cache_data(ttl=3600, show_spinner=False)
def _tts(text, lang):
    answer = _run("tts", lang, None, {"input": [{"source": text}]}, {"gender": "female"})
    return base64.b64decode(answer["audio"][0]["audioContent"])


def tts(text, lang):
    """Text to speech in `lang`. Returns WAV bytes, or None if it did not work."""
    if not ready() or not (text or "").strip():
        return None
    try:
        return _tts(text, lang)
    except Exception as error:
        _note(error)
        return None


@st.cache_data(show_spinner=False)
def _ui_dictionary(lang, items):
    texts = [english for _key, english in items]
    done = translate_many(texts, "en", lang)
    return {key: text for (key, _english), text in zip(items, done)}


def ui_text(lang, items):
    """Machine-translate screen text. items = ((key, english), ...). Returns {key: text} or {}."""
    if not ready() or time.time() < st.session_state.get("bhashini_pause_until", 0):
        return {}
    try:
        return _ui_dictionary(lang, items)
    except Exception as error:
        _note(error)
        st.session_state["bhashini_pause_until"] = time.time() + 60  # do not retry on every click
        return {}
