#!/usr/bin/env python3
"""Deterministic off-screen renderer: Chromium canvas -> PNG frames -> H.264/AAC MP4."""
import argparse, base64, json, os, pathlib, re, subprocess, tempfile
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--project',default='project.json'); ap.add_argument('--output',default='output'); ap.add_argument('--chromium',default=os.environ.get('CHROMIUM_PATH')); args=ap.parse_args()
    source=pathlib.Path(args.project); out=pathlib.Path(args.output); out.mkdir(parents=True,exist_ok=True)
    if source.stat().st_size>24*1024*1024: raise ValueError('Project larger than 24 MiB')
    job=json.loads(source.read_text(encoding='utf-8')); assert job.get('version')==11,'Use a V11 cloud project'; s=job.get('settings',{})
    if s.get('quality') not in ['1280x720','1920x1080','720x1280','1080x1920'] or str(s.get('fps')) not in ['30','60']: raise ValueError('Unsupported resolution or frame rate')
    if not isinstance(s.get('script'),str) or len(s['script'])>100000: raise ValueError('Invalid script')
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True, executable_path=args.chromium, args=['--no-sandbox','--disable-dev-shm-usage'])
        page=browser.new_page(viewport={'width':1280,'height':900}); page.on('pageerror',lambda e:print('Browser error:',e,flush=True)); page.route('http://**/*',lambda route:route.abort()); page.route('https://**/*',lambda route:route.abort())
        page.set_content((ROOT/'index.html').read_text(encoding='utf-8'),wait_until='load'); page.evaluate('document.fonts.ready'); info=page.evaluate('(job)=>ESCloud.init(job)',job); print(json.dumps(info),flush=True)
        audio=pathlib.Path(tmp)/'mix.wav'; size=page.evaluate('()=>ESCloud.audio()'); chunk=1024*1024
        with audio.open('wb') as af:
            for offset in range(0,size,chunk): af.write(base64.b64decode(page.evaluate('([o,n])=>ESCloud.audioChunk(o,n)',[offset,chunk]).split(',',1)[1]))
        filename=re.sub(r'[^\w .-]','_',info['title']).strip(' .')[:110] or 'EntitySquid'; dest=out/(filename+'.mp4'); partial=out/(filename+'.partial.mp4');
        (out/'thumbnail.png').write_bytes(base64.b64decode(page.evaluate('()=>ESCloud.thumbnail()')))
        (out/'upload-kit.txt').write_text('Title: '+(s.get('uploadTitle') or info['title'])+'\n\nDescription:\n'+s.get('description','')+'\n\nTags:\n'+s.get('tags','')+'\n\nPinned comment:\n'+s.get('comment',''),encoding='utf-8')
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate',str(info['fps']),'-vcodec','png','-i','pipe:0','-i',str(audio),'-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-af','apad','-shortest','-movflags','+faststart',str(partial)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE); total=info['frames']; last=-1
        try:
            for start in range(0,total,8):
                frames=page.evaluate('([start,count])=>ESCloud.frames(start,count)',[start,min(8,total-start)])
                for frame in frames: proc.stdin.write(base64.b64decode(frame))
                pc=(start+len(frames))*100//total
                if pc//5!=last: print(f'Rendered {start+len(frames)}/{total} frames ({pc}%)',flush=True); last=pc//5
            proc.stdin.close()
            if proc.wait(): raise RuntimeError('FFmpeg failed')
            probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(partial)])); streams=probe['streams']; v=next(x for x in streams if x['codec_type']=='video'); a=next(x for x in streams if x['codec_type']=='audio'); duration=float(probe['format']['duration']);
            if v['codec_name']!='h264' or a['codec_name']!='aac' or (v['width'],v['height'])!=(info['w'],info['h']) or abs(duration-info['duration'])>0.25: raise RuntimeError('Output verification failed')
            partial.replace(dest); (out/'render-info.json').write_text(json.dumps({'project':info,'output':{'file':dest.name,'duration':duration,'video':'H.264','audio':'AAC','width':v['width'],'height':v['height']}},indent=2)); print('Verified MP4:',dest,flush=True)
        finally:
            if proc.poll() is None: proc.kill(); proc.wait()
            if partial.exists(): partial.unlink()
            browser.close()
if __name__=='__main__': main()
