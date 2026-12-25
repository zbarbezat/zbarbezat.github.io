"""statics.py without the window units and porch lantern, which block.py models itself. Output: statics3d.png"""
D = "/Users/zak/src/site-redesign/street/"
fx = open(D + "fixtures.py").read()
a = fx.index("for (ox, oy), s, front, back in ACS:")
fx = fx[:a] + "ACS = []\n" + fx[a:fx.index("# porch lantern")]
st = open(D + "statics.py").read()
call = "exec(open('/Users/zak/src/site-redesign/street/fixtures.py').read())"
assert st.count(call) == 1
st = st.replace(call, "exec(fx)").replace("street/statics.png'", "street/statics3d.png'")
st = "\n".join(l for l in st.split("\n") if "spill from the porch lantern" not in l)
exec(st)
