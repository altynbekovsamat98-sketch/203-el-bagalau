# Montage: slow-motion vertical (1080x1920) reel of the college parents' meeting.
# usage: python3 build.py <uploads_dir> <work_dir>
import subprocess, os, sys, glob
SRC, W = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(W, exist_ok=True); os.chdir(W)
FPS, XF, SPEED, END = 30, 0.8, 0.5, 4.5
FONT = "DejaVu Sans"

def src(n): return glob.glob(f"{SRC}/*IMG_{n}.mov")[0]
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
def run(a): subprocess.run(["ffmpeg","-y","-v","error"]+a, check=True)

# (clip, Ken Burns drift: zoom-in / pan direction)
order = [("6967","in"), ("6970","right"), ("6971","left"), ("6969","in")]
durs = []
for i,(n,mv) in enumerate(order):
    d = dur(src(n)) / SPEED - 0.1
    durs.append(d)
    if mv == "in":   # slow push-in
        z = f"(1+0.08*t/{d})"
        geo = f"scale=w='trunc(1080*{z}/2)*2':h='trunc(1920*{z}/2)*2':eval=frame,crop=1080:1920"
    else:
        sgn = "" if mv == "right" else "-"
        geo = f"scale=1188:2112,crop=1080:1920:x='54+{sgn}50*(2*t/{d}-1)':y=96"
    vf = (f"setpts=PTS/{SPEED},fps={FPS},{geo},"
          "eq=contrast=1.07:saturation=1.15:brightness=0.015:gamma=1.02,"
          "unsharp=5:5:0.6,vignette=angle=PI/5,format=yuv420p")
    run(["-i",src(n),"-vf",vf,"-t",f"{d:.3f}","-an","-c:v","libx264","-crf","17","-preset","medium",f"c{i}.mp4"])
    print("clip", n, round(d,2), flush=True)

# end card: blurred, darkened freeze of the last shot
run(["-sseof","-0.1","-i",f"c{len(order)-1}.mp4","-frames:v","1","last.png"])
run(["-loop","1","-framerate",str(FPS),"-i","last.png","-vf",
     "boxblur=25:3,eq=brightness=-0.22:saturation=0.8,format=yuv420p",
     "-t",str(END),"-c:v","libx264","-crf","17","end.mp4"])
durs.append(END)

# start times of each segment on the timeline
starts=[0.0]
for d in durs[:-1]: starts.append(starts[-1]+d-XF)
total = starts[-1]+END

def ts(x):
    h=int(x//3600); m=int(x%3600//60); s=x%60
    return f"{h}:{m:02d}:{s:05.2f}"
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Small,{FONT},44,&H00FFFFFF,&H00FFFFFF,&H64000000,&H96000000,1,0,0,0,100,100,6,0,1,2,3,2,60,60,0
Style: Title,{FONT},84,&H00FFFFFF,&H00FFFFFF,&H50000000,&H96000000,1,0,0,0,100,100,2,0,1,3,4,2,60,60,0
Style: Gold,{FONT},50,&H0045C8FF,&H0045C8FF,&H64000000,&H96000000,1,0,0,0,100,100,2,0,1,2,3,2,60,60,0
Style: Cap,{FONT},50,&H00FFFFFF,&H00FFFFFF,&H64000000,&HA0000000,1,0,0,0,100,100,1,0,1,2,3,2,60,60,0

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
s0,e0 = 0.6, starts[1]+0.3
ass += f"Dialogue: 1,{ts(0)},{ts(starts[1]+XF)},Small,,0,0,0,,{{\\an7\\pos(0,1380)\\p1\\1c&H000000&\\1a&H60&\\bord0\\shad0\\fad(500,600)}}m 0 0 l 1080 0 l 1080 540 l 0 540{{\\p0}}\n"
ass += f"Dialogue: 2,{ts(s0)},{ts(e0)},Small,,0,0,0,,{{\\an5\\pos(540,1470)\\fad(600,500)}}КОЛЛЕДЖ ІШІЛІК\n"
ass += f"Dialogue: 2,{ts(s0+0.4)},{ts(e0)},Title,,0,0,0,,{{\\an5\\pos(540,1580)\\fad(700,500)\\t(0,700,\\fscx100\\fscy100)\\fscx90\\fscy90}}АТА-АНАЛАР\n"
ass += f"Dialogue: 2,{ts(s0+0.5)},{ts(e0)},Title,,0,0,0,,{{\\an5\\pos(540,1680)\\fad(700,500)\\t(0,700,\\fscx100\\fscy100)\\fscx90\\fscy90}}ЖИНАЛЫСЫ\n"
ass += f"Dialogue: 2,{ts(s0+1.0)},{ts(e0)},Gold,,0,0,0,,{{\\an5\\pos(540,1790)\\fad(600,500)}}18.12.2026\n"
c1 = starts[1]+0.6
ass += f"Dialogue: 2,{ts(c1)},{ts(starts[2]+0.4)},Cap,,0,0,0,,{{\\an2\\pos(540,1760)\\fad(500,500)}}Бала қауіпсіздігі – басты назарда\\N{{\\fs40\\1c&H45C8FF&}}отбасы, колледж және қоғам\n"
ea = starts[-1]+0.4
ass += f"Dialogue: 2,{ts(ea)},{ts(total)},Title,,0,0,0,,{{\\an5\\pos(540,880)\\fs76\\fad(800,0)}}Белсенділіктеріңізге\\Nрахмет!\n"
ass += f"Dialogue: 2,{ts(ea+0.7)},{ts(total)},Gold,,0,0,0,,{{\\an5\\pos(540,1120)\\fs44\\fad(800,0)}}Балалар қауіпсіздігі –\\Nортақ міндетіміз\n"
open("subs.ass","w").write(ass)

subprocess.run([sys.executable, os.path.join(HERE,"music.py"), "music.wav", f"{total:.2f}"], check=True)

inp=[]; chain=[]; last="0:v"
for i in range(len(durs)):
    inp += ["-i", f"c{i}.mp4" if i < len(order) else "end.mp4"]
for i in range(1,len(durs)):
    chain.append(f"[{last}][{i}:v]xfade=transition=fade:duration={XF}:offset={starts[i]:.3f}[v{i}]"); last=f"v{i}"
fc = ";".join(chain)+f";[{last}]fade=t=in:st=0:d=0.8,fade=t=out:st={total-1.2:.2f}:d=1.2,ass=subs.ass[vout]"
na = len(durs)
fc += f";[{na}:a]afade=t=out:st={total-2.5:.2f}:d=2.5,volume=0.9[aout]"
run(inp+["-i","music.wav","-filter_complex",fc,"-map","[vout]","-map","[aout]",
         "-c:v","libx264","-crf","19","-preset","slow","-profile:v","high","-pix_fmt","yuv420p",
         "-c:a","aac","-b:a","192k","-movflags","+faststart","-t",f"{total:.2f}","final.mp4"])
print("total", round(total,2))
