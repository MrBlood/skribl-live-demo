"""Title each clip and join them. usage: compose3b.py OUTDIR"""
import sys, subprocess, pathlib
OUT = pathlib.Path(sys.argv[1])
F = "/usr/share/fonts/opentype/inter/"
CLIPS = [("1-sheet", "Before Play", "Still, or Draws itself"),
         ("2-draws", "Draws itself", "once, as it comes into view, in about 4 seconds"),
         ("3-own", "One of your own", "drawn by you, on your own colour"),
         ("4-mid", "Opened while it draws", "it comes off just as it is"),
         ("5-reduce", "Reduce Motion", "there finished, fading in"),
         ("6-full", "Full screen (a fix)", "the paper stays on the drawing")]
made = []
for name, title, line in CLIPS:
    d = OUT / name
    (d / "title.txt").write_text(title); (d / "line.txt").write_text(line)
    vf = (f"drawbox=x=0:y=0:w=iw:h=176:color=white@0.92:t=fill,"
          f"drawtext=fontfile={F}Inter-SemiBold.otf:textfile={d}/title.txt:x=(w-text_w)/2:y=34:fontsize=58:fontcolor=0x1f1b2e,"
          f"drawtext=fontfile={F}Inter-Regular.otf:textfile={d}/line.txt:x=(w-text_w)/2:y=110:fontsize=34:fontcolor=0x3d3654,"
          f"scale=804:1748,fps=30,format=yuv420p")
    out = OUT / f"{name}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(d / "frames.txt"),
                    "-vf", vf, "-c:v", "libx264", "-crf", "21", "-preset", "medium", "-movflags", "+faststart", str(out)], check=True)
    made.append(out)
(OUT / "list.txt").write_text("".join(f"file '{m}'\n" for m in made))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "list.txt"),
                "-c", "copy", "-movflags", "+faststart", str(OUT / "before-play.mp4")], check=True)
print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size", "-of", "compact", str(OUT / "before-play.mp4")],
                     capture_output=True, text=True).stdout)
