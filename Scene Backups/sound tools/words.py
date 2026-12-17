"""Flags clips that may have words in them (faster-whisper, run on this PC). Only a first sieve: a person has to listen."""
import sys, json, os
from faster_whisper import WhisperModel
src = sys.argv[1]; m = WhisperModel('large-v3', device='cuda', compute_type='int8_float16')
todo = [(x['need'] + ' ' + str(x['n']), os.path.join(src, 'fs', os.path.basename(x['dl_file']))) for x in json.load(open(src + '/list.json', encoding='utf8'))] if os.path.isdir(src) else [(a, a) for a in sys.argv[1:]]
for n, f in todo:
    seg, i = m.transcribe(f, vad_filter=False, condition_on_previous_text=False, beam_size=5)
    print(n, i.language, f"{i.language_probability:.2f}", ' / '.join(f"[{s.start:.0f}-{s.end:.0f} none {s.no_speech_prob:.2f} logp {s.avg_logprob:.2f}] {s.text.strip()}" for s in seg)[:900], flush=True)
