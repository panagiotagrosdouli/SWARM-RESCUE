import sys,json,xml.etree.ElementTree as ET
from pathlib import Path
from swarm_rescue.obstacles import world
c=json.loads(Path("gazebo/demo_config.json").read_text());p=c["payload"];size=p["size"];free=world(p["seed"],size)
root=ET.parse("gazebo/world.sdf");w=root.getroot().find("world")
for x in range(size):
    for y in range(size):
        if (x,y) in free:continue
        model=ET.SubElement(w,"model",name=f"obstacle_{x}_{y}");ET.SubElement(model,"static").text="true";ET.SubElement(model,"pose").text=f"{x*.65} {y*.65} .18 0 0 0"
        link=ET.SubElement(model,"link",name="link")
        for tag in ("collision","visual"):
            item=ET.SubElement(link,tag,name=tag);geom=ET.SubElement(item,"geometry");box=ET.SubElement(geom,"box");ET.SubElement(box,"size").text=".42 .42 .36"
            if tag=="visual":ET.SubElement(ET.SubElement(item,"material"),"diffuse").text=".35 .4 .48 1"
root.write(sys.argv[1],encoding="utf-8",xml_declaration=True)
