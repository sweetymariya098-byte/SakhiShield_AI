"""Check your Bhashini keys. Run in the black window:   python bhashini_test.py

It reads .streamlit/secrets.toml, then tries translation, text-to-speech and
(optionally) speech-to-text for a few languages, and tells you what worked.
It never prints your keys.
"""
import base64
import sys
import tomllib
from pathlib import Path

import requests

CONFIG_URL = "https://meity-auth.ulcacontrib.org/ulca/apis/v0/model/getModelsPipeline"
PIPELINE_ID = "64392f96daac500b55c543cd"

# All 22 scheduled languages (ISO codes used by Bhashini)
LANGUAGES = {
    "as": "Assamese", "bn": "Bengali", "brx": "Bodo", "doi": "Dogri", "gu": "Gujarati",
    "hi": "Hindi", "kn": "Kannada", "ks": "Kashmiri", "kok": "Konkani", "mai": "Maithili",
    "ml": "Malayalam", "mni": "Manipuri", "mr": "Marathi", "ne": "Nepali", "or": "Odia",
    "pa": "Punjabi", "sa": "Sanskrit", "sat": "Santali", "sd": "Sindhi", "ta": "Tamil",
    "te": "Telugu", "ur": "Urdu",
}


def load_keys():
    path = Path(".streamlit") / "secrets.toml"
    if not path.exists():
        sys.exit("Cannot find .streamlit\\secrets.toml in this folder. Create it first.")
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    return data["bhashini"]["user_id"], data["bhashini"]["ulca_api_key"]


def run(uid, key, task, src, tgt, input_data, extra=None):
    language = {"sourceLanguage": src}
    if tgt:
        language["targetLanguage"] = tgt
    first = requests.post(
        CONFIG_URL,
        json={"pipelineTasks": [{"taskType": task, "config": {"language": language}}],
              "pipelineRequestConfig": {"pipelineId": PIPELINE_ID}},
        headers={"userID": uid, "ulcaApiKey": key, "Content-Type": "application/json"},
        timeout=30,
    )
    first.raise_for_status()
    info = first.json()
    endpoint = info["pipelineInferenceAPIEndPoint"]
    config = {"language": language, "serviceId": info["pipelineResponseConfig"][0]["config"][0]["serviceId"]}
    config.update(extra or {})
    second = requests.post(
        endpoint["callbackUrl"],
        json={"pipelineTasks": [{"taskType": task, "config": config}], "inputData": input_data},
        headers={endpoint["inferenceApiKey"]["name"]: endpoint["inferenceApiKey"]["value"],
                 "Content-Type": "application/json"},
        timeout=60,
    )
    second.raise_for_status()
    return second.json()["pipelineResponse"][0]


def main():
    uid, key = load_keys()
    print("Keys found. Testing 22 languages (translation English -> language, then text-to-speech)...\n")
    sentence = "You are not alone. Call 112 in an emergency."
    good_translation, good_speech = [], []
    for code, name in LANGUAGES.items():
        try:
            out = run(uid, key, "translation", "en", code, {"input": [{"source": sentence}]})
            text = out["output"][0]["target"]
            good_translation.append(name)
            result = "translation OK: " + text[:40]
        except Exception as error:
            result = "translation FAILED (" + type(error).__name__ + ")"
        try:
            out = run(uid, key, "tts", code, None, {"input": [{"source": sentence}]}, {"gender": "female"})
            base64.b64decode(out["audio"][0]["audioContent"])
            good_speech.append(name)
            result += " | speech OK"
        except Exception as error:
            result += " | speech FAILED (" + type(error).__name__ + ")"
        print(name.ljust(10), result)
    print("\nTranslation works for", len(good_translation), "of 22 languages.")
    print("Text-to-speech works for", len(good_speech), "of 22 languages.")
    print("Please take a photo of this screen and send it to me (your keys are not shown).")


if __name__ == "__main__":
    main()
