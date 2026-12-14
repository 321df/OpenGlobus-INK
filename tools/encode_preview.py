"""Mux the 98 Cycles frames into two optional, browser-friendly preview formats."""
import pathlib,subprocess,shutil
root=pathlib.Path(__file__).resolve().parents[1]
ff=shutil.which('ffmpeg')
if not ff:
    from imageio_ffmpeg import get_ffmpeg_exe
    ff=get_ffmpeg_exe()
for i in range(98):
    assert (root/f'build/preview/{i:03}.png').is_file()
def run(args):
    subprocess.run([ff,'-loglevel','error','-y','-framerate','12','-i',str(root/'build/preview/%03d.png'),*args],check=True)
run(['-crf','16','-pix_fmt','yuv420p','-vcodec','libx264','-movflags','+faststart',str(root/'assets/assembly.mp4')])
run(['-filter_complex','fps=9,scale=600:-2:flags=lanczos,split[pal][im];[pal]palettegen=stats_mode=full[p];[im][p]paletteuse=dither=bayer:bayer_scale=3','-loop','0',str(root/'assets/assembly.gif')])
