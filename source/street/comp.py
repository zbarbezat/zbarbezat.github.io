"""composite test frames over the photo: comp.py DIR OUT_PREFIX"""
import json, subprocess, sys
d, pre = sys.argv[1], sys.argv[2]
m = json.load(open(d + "/meta.json")); W, H = m["res"]
for f in m["frames"]:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "plate.jpg", "-i", f"{d}/f{f['i']:03d}.png", "-filter_complex",
                    f"[0]scale={W}:{H}[b];[b][1]overlay={round(f['x']*W)}:{round(f['y']*H)}", "-frames:v", "1", "-q:v", "3", f"{pre}{f['i']:03d}.jpg"], check=True)
    print(f"{pre}{f['i']:03d}.jpg")
