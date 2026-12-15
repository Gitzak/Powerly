from pathlib import Path
from PIL import Image, ImageDraw

out = Path("assets")
im = Image.new("RGBA", (256,256))
d = ImageDraw.Draw(im)
d.rounded_rectangle((4,4,252,252), 62, "#55ecc4")
d.polygon([(148,26),(55,145),(117,145),(101,231),(201,105),(137,105)],"#11232b")
im.save(out/"power.ico",sizes=[(s,s) for s in (16,20,24,32,48,64,128,256)])
arrow = Image.new("RGBA", (24, 16))
ImageDraw.Draw(arrow).line([(2,3),(12,13),(22,3)], fill="#c7d5e6", width=3)
arrow.save(out/"arrow.png")
