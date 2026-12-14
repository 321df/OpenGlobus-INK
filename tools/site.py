"""Package the generated 3D viewer and static preview for offline or static hosting."""
from pathlib import Path
import shutil,zipfile
root=Path(__file__).resolve().parents[1]
site=root/'build/site'
archive=root/'build/OpenGlobus-Viewer.zip'
names=['index.html','README.md','LICENSE','NOTICE.md','LICENSE-ASSETS.txt',
       'References/Index.csv','third_party/Liberation-COPYRIGHT.txt','Assembly/Checks/Rig.json']
names+=['docs/'+p for p in ('experiments.md','build.md','map.md')]
names+=['Checks/'+p for p in ('Model.json','Playback.json','Viewer_test.json','Viewer_bench.json','Parts.csv',
    'Evidence.csv','Axes.csv','Expressions.csv','Contact_links.csv','Pairs.csv','Landing_runs.csv','Landing_trace.csv','Landing_rows.csv','Landing_bounds.csv')]
names+=['assets/'+p for p in ['mark.svg','site.css','assembly.mp4','assembly.gif']+[f'{i:02d}.jpg' for i in (0,1,2,4,6,12,13,15,24,45)]]
names+=['Viewer/'+p for p in ('index.html','bench.html','app.css','bench.css','app.js','bench.js','THREE-LICENSE.txt')]
names+=['Viewer/data/'+p+'.js' for p in ['landing','table','motion']+[f'pack{i:02d}' for i in range(33)]+[f'img{i}' for i in range(7)]]
for name in names:
    if not (root/name).is_file():raise FileNotFoundError(name)
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for name in names:
        dst=site/name
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(root/name,dst)
        z.write(dst,'OpenGlobus-Viewer/'+name)
# GitHub Pages serves raw Markdown as downloads. Use the rendered docs on
# GitHub when online and keep relative file links inside the offline ZIP.
for page in ('Viewer/index.html','Viewer/bench.html'):
    file=site/page
    source=file.read_text(encoding='utf8').replace('.js"></script>', '.js?v=091"></script>')
    source=source.replace('</head>', '<link rel="icon" href="../assets/mark.svg">\n</head>')
    source=source.replace('../docs/experiments.md','https://github.com/321df/OpenGlobus-INK/blob/main/docs/experiments.md')
    file.write_bytes(source.encode())
app=site/'Viewer/app.js'
app.write_bytes(app.read_bytes().replace(b'../README.md',b'https://github.com/321df/OpenGlobus-INK#readme'))
home=site/'index.html'
home.write_bytes(home.read_bytes().replace(b'.jpg"',b'.jpg?v=091"').replace(b".jpg'",b".jpg?v=091'").replace(b'.mp4"',b'.mp4?v=091"'))
(site/'.nojekyll').touch()
print(archive,archive.stat().st_size,'bytes',len(names),'files')
