"""Check timing, streams and a full decode of the delivered file."""
import json,subprocess,sys
from fractions import Fraction
from pathlib import Path

def check(path):
    f=str(Path(path).resolve(strict=True))
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',f]))
    tracks=data['streams']
    v=next(x for x in tracks if x['codec_type']=='video')
    a=next(x for x in tracks if x['codec_type']=='audio')
    errors=[]
    if (v['width'],v['height'])!=(1440,2560):errors.append('expected 1440 x 2560')
    if any(Fraction(v[k])!=60 for k in ('avg_frame_rate','r_frame_rate')):errors.append('expected 60 fps')
    if v['codec_name']!='h264' or v['pix_fmt']!='yuv420p' or a['codec_name']!='aac':errors.append('expected H.264 yuv420p + AAC')
    if abs(float(v['duration'])-float(a['duration']))>.08:errors.append('check A/V end times')
    if abs(float(v['duration'])*60-int(v['nb_frames']))>1:errors.append('frame count mismatch')
    if errors:raise SystemExit(', '.join(errors))
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',f,'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    print('PASS',v['nb_frames'],'frames',v['duration'],'seconds',f)
if __name__=='__main__':check(sys.argv[1])
