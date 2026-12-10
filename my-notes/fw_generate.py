"""Fourth-wall audio (everyone_kills_one): generate every voice take and foley layer with ElevenLabs into my-notes/fw_takes/.
Voice: Adam (same voice id as the video). Line 1 uses the video's own model/settings (multilingual_v2, stability .45); the emotional
lines use eleven_v3 (audio tags) with several takes each so the best can be picked. Nothing is overwritten if the file exists."""
import base64, json, os, sys, urllib.request
sys.path.insert(0, ".")
import settings
KEY = settings.key("ELEVENLABS_API_KEY")
VOICE = "pNInz6obpgDQGcFmaJgB"
OUT = "my-notes/fw_takes"

def post(url, body, accept="audio/mpeg"):
    r = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"xi-api-key": KEY, "Content-Type": "application/json", "Accept": accept})
    try:
        return urllib.request.urlopen(r, timeout=300).read()
    except urllib.error.HTTPError as e:
        raise RuntimeError("HTTP %d %s" % (e.code, e.read()[:300].decode("utf8", "replace")))

def tts(name, text, model="eleven_v3", stability=0.5, style=None):
    p = "%s/%s.mp3" % (OUT, name)
    if os.path.exists(p): return p
    vs = dict(stability=stability, similarity_boost=0.8)
    if style is not None: vs["style"] = style
    open(p, "wb").write(post("https://api.elevenlabs.io/v1/text-to-speech/%s" % VOICE, dict(text=text, model_id=model, voice_settings=vs)))
    print("voice", name, os.path.getsize(p)); return p

def sfx(name, text, dur, infl=0.5):
    p = "%s/%s.mp3" % (OUT, name)
    if os.path.exists(p): return p
    open(p, "wb").write(post("https://api.elevenlabs.io/v1/sound-generation", dict(text=text, duration_seconds=dur, prompt_influence=infl)))
    print("sfx", name, os.path.getsize(p)); return p

# line 1 with character timings, to cut it inside the word "kill"
p = "%s/l1.json" % OUT
if not os.path.exists(p):
    d = json.loads(post("https://api.elevenlabs.io/v1/text-to-speech/%s/with-timestamps" % VOICE,
                        dict(text="In this town, everyone is allowed to kill someone.", model_id="eleven_multilingual_v2",
                             voice_settings=dict(stability=0.45, similarity_boost=0.8)), "application/json"))
    open("%s/l1.mp3" % OUT, "wb").write(base64.b64decode(d["audio_base64"]))
    json.dump(d["alignment"], open(p, "w"))
    print("l1 ok")

LINES = {
 "mm":     ["[muffled, panicked] Mmph! Mmh... mmmph!", "[muffled through a hand over his mouth, terrified] Mmmph! Mmh! Mmmmph!", "[panicked, muffled] Mmph... mmh! Mmmph!"],
 "startle": ["[startled gasp] Hh—!", "[sharp frightened inhale] Hh— mmph!"],
 "gasp":   ["[desperate gasping inhale, then panting] Hah... hah... hah...", "[gasps loudly, breathless, trembling] Hhaah... hah... hah..."],
 "what":   ["[out of breath, terrified, voice shaking] Wha— what are you doing?", "[gasping, scared, trembling] What— what are you doing?"],
 "wait":   ["[breathing hard, realizing, terrified] Wait... wait, wait, wait...", "[panicked whisper] Wait... wait, wait... wait..."],
 "noplease": ["[voice shaking, pleading] No... please.", "[barely audible, trembling] No... please."],
 "dont":   ["[trembling, pleading] Please... don't do this.", "[shaky, desperate] Please, don't do this."],
 "didnt":  ["[voice cracking, panicked] I— I didn't do anything!", "[cracking voice, frantic] I... I didn't do anything!"],
 "begging": ["[crying, trembling, breathless] Please, man... I'm begging you.", "[sobbing, shaking] Please, man... I'm begging you."],
 "final":  ["[screaming, desperate, raw] No, no, no— PLEASE!", "[desperate scream, voice breaking] No, no, no— PLEASE!"],
}
for k, texts in LINES.items():
    for i, t in enumerate(texts):
        tts("%s_%d" % (k, i), t)
sfx("chair", "a wooden chair scraping a short distance on a wooden floor, close microphone, quiet room", 1.5)
sfx("rustle", "sudden clothing and fabric rustle, someone grabbing a person from behind, close microphone, no voices", 1.5)
sfx("handcover", "a hand clamping over a mouth, soft cloth muffle thump, close microphone, no voices", 1.0)
sfx("nasal", "a frightened person breathing fast and irregularly through their nose, muffled, close microphone, no words", 4.0, 0.6)
sfx("shaky", "a person breathing shakily and quietly, scared, close microphone, no words", 3.0, 0.6)
sfx("cloth2", "a brief soft clothing movement, one slow fabric shift, close microphone", 1.0)
sfx("shot1", "a single pistol gunshot fired indoors, cinematic, dry, sharp crack with short room reverb, no voices", 2.0, 0.7)
sfx("shot2", "a single pistol gunshot fired indoors, cinematic, dry, sharp crack with short room reverb, no voices", 2.0, 0.7)
