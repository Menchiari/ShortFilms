"""T02 of the lens-match requests: same as prompts_v18.py, only the words that asked for age are changed.
Run: python3 prompts_v18_T02.py sh020 sh090   (prints the Sunburst prompts)"""
import sys
import prompts_v18 as P
TAIL = ("Real worn materials, nothing glossy, nothing new or clean.",
        "Keep the wear exactly as it is in image 1: the same amount of rust, stains and peeling paint, in the same places, none added.")
EXTRA = {"sh020": ("Hard midday sun, real salt, rust and flaking paint.", "Hard midday sun."),
         "sh030": ("Dim practical light, smoke haze, real grease, scuffs and water stains.", "Dim practical light, smoke haze."),
         "sh040": ("Hard sun, real salt, rust and flaking paint.", "Hard sun."),
         "sh060": ("Water splashing at the platform, real wet wood and flaking paint.", "Water splashing at the platform, real wet wood."),
         "sh070": ("Hard sun with sharp shadows, real salt, rust drips and flaking paint.", "Hard sun with sharp shadows."),
         "sh080": ("Real grease, scuffs, stains and condensation.", "Real condensation."),
         "sh090": ("Low warm sunset light, real rust and flaking paint.", "Low warm sunset light.")}
def requests(names):
    out = []
    for r in P.requests([s for s in P.SHOTS if s[0] in names]):
        n = P.SHOTS[r["index"] // 2][0]
        for a, b in [TAIL] + ([EXTRA[n]] if n in EXTRA else []):
            assert r["params"]["prompt"].count(a) == 1, (n, a)
            r["params"]["prompt"] = r["params"]["prompt"].replace(a, b)
        out.append(r)
    return out
if __name__ == "__main__":
    for r in requests(sys.argv[1:] or [s[0] for s in P.SHOTS]):
        if r["params"]["model"] == "gpt_image_2_6": print(P.SHOTS[r["index"] // 2][0], r["params"]["prompt"], "", sep="\n")
