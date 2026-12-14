"""Export recalculated surfaces after 1,082 pulses for the reassembly sweep."""
from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timing import *
src=(S/'extract.py').read_text('utf8')
src=src[:src.index(" v['Explode']")]+"""
 (W/'orbited.json').write_text(json.dumps(tree,ensure_ascii=False),'utf8')
main()
"""
src=src.replace("v=rest();dg=", "sc.frame_set(1791);bpy.context.view_layer.update();dg=").replace("'geometry.bin'","'orbited.bin'")
exec(compile(src,str(S/'extract.py'),'exec'),{'__file__':str(S/'extract.py')})
