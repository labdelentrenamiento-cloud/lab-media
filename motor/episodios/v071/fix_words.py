"""Reajusta los tiempos de subtítulos de tokens numéricos (peso = sílabas habladas)."""
import json, re
SP = {"0,8": 5, "g": 2, "49": 6, "300": 3, "1,6": 5, "2,2": 4, "70": 3, "112": 4, "154": 8, "1": 1, "×": 1, "3": 1, "4": 2}
def syl(w):
    b = re.sub(r"[.,!?…:¿]+$", "", w.lstrip("¿"))
    if b in SP: return SP[b]
    return max(1, len(re.findall(r"[aeiouáéíóúü]+", w.lower())))
tl = json.load(open("timeline.json"))
for ln in tl["lines"]:
    words = [x["w"] for x in ln["words"]]
    wts = [syl(w) + (0.6 if re.search(r"[.,!?…:]$", w) else 0) for w in words]
    tot = sum(wts); acc = 0; t = ln["start"]; voiced = ln["dur"] - 0.12; out = []
    for w, g in zip(words, wts):
        s = t + 0.04 + voiced * acc / tot; acc += g
        out.append({"w": w, "s": round(s, 3), "e": round(t + 0.04 + voiced * acc / tot, 3)})
    ln["words"] = out
json.dump(tl, open("timeline.json", "w"), ensure_ascii=False, indent=1)
print("ok")
