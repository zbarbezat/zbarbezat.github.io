import json,urllib.request,subprocess,os
UA="site-render-research/1.0"
def get(k): return json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/files/{k}",headers={"User-Agent":UA}),timeout=30))
def dl(u,p):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    if not os.path.exists(p): subprocess.run(["curl","-sfL","-m","300","-A",UA,"-o",p,u],check=True)
models="metal_office_desk mid_century_lounge_chair painted_wooden_shelves potted_plant_01 office_notepads stationery_supplies alarm_clock_01 hanging_picture_frame_01 caged_hanging_light boombox plastic_crate_01 vintage_suitcase spray_paint_bottles modular_electric_cables wooden_stool_01 ladder_sectioned_01 steel_frame_shelves_01 wall_clock industrial_wall_lamp cardboard_box_01 postcard_set_01 utility_box_01 side_table_tall_01 old_bed_frame throw_pillows_01 ClassicNightstand_01 Ukulele_01 potted_plant_02 standing_picture_frame_01 Lantern_01".split()
for m in models:
    e=get(m)["blend"]["1k"]["blend"]; dl(e["url"],f"models/{m}/{m}.blend")
    for rel,i in e.get("include",{}).items():
        assert ".." not in rel and not rel.startswith("/")
        dl(i["url"],f"models/{m}/{rel}")
    print("ok",m,flush=True)
for t in "brick_wall_02 concrete_floor_worn_001 wood_planks_dirt dirty_carpet".split():
    f=get(t)
    for k,o in [("Diffuse","diff"),("Rough","rough"),("nor_gl","nor")]: dl(f[k]["2k"]["jpg"]["url"],f"tex/{t}/{o}.jpg")
    print("ok tex",t,flush=True)
