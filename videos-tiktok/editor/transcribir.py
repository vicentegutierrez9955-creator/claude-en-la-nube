import sys, json
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[1], device='cpu', compute_type='int8', cpu_threads=4)
for f in sys.argv[2:]:
    segs, info = m.transcribe(f, language='es', word_timestamps=True, vad_filter=False, beam_size=5, initial_prompt='Video para pymes de Chile. STPyme, Tuerkit, Ecotuerca, hackathon FAE USACH, ERP, taller mecánico.')
    out = []
    for s in segs:
        out.append({'start': s.start, 'end': s.end, 'text': s.text, 'words': [{'w': w.word, 's': w.start, 'e': w.end} for w in s.words]})
        print(f'[{s.start:6.2f}-{s.end:6.2f}] {s.text}', flush=True)
    json.dump(out, open(f.replace('.wav', '.json'), 'w'), ensure_ascii=False, indent=1)
