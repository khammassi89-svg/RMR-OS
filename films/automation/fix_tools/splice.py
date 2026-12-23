"""splice.py <project> <hf|hf-v> <old.mp4> <out.mp4> <segs.json>
segs: [["old",a,b],["new",a,b],...] in film order; "old" = seconds of the old render kept, "new" = seconds of the NEW timeline rendered now.
Patches are kept in renders/sp_<comp>_*.mp4 (delete to render again)."""
import json,os,subprocess,sys
P,comp,old,out,sj=sys.argv[1:6]; S=json.load(open(sj)); os.chdir(P); F=30; q=lambda t:round(t*F)/F
env=dict(os.environ,CHROME='/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell',HYPERFRAMES_PUPPETEER_CORE='/opt/node22/lib/node_modules/puppeteer-core')
ins=['-i',old]; fc=[]; lab=''; n=1
for k,(t,a,b) in enumerate(S):
    a,b=q(a),q(b)
    if t=='new':
        p=os.path.abspath(f'renders/sp_{comp}_{a:.3f}-{b:.3f}.mp4')
        if not os.path.exists(p):
            subprocess.run(['npx','--yes','hyperframes@0.10.36','render','-q','delivery','--start',f'{a:.6f}','--end',f'{b:.6f}','-o',p],cwd=comp,env=env,check=True,stdout=open(f'renders/sp_{comp}.log','a'),stderr=subprocess.STDOUT)
        print('rendered',a,b,flush=True); ins+=['-i',p]; i,x,y=n,0,b-a; n+=1
    else: i,x,y=0,a,b
    d=y-x; f=.012
    fc.append(f'[{i}:v]trim={max(0,x-.004):.4f}:{y-.004:.4f},setpts=PTS-STARTPTS,fps=30,format=yuv420p,setsar=1[v{k}]')
    fc.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim={x:.4f}:{y:.4f},asetpts=PTS-STARTPTS,apad=whole_dur={d:.4f},atrim=0:{d:.4f},afade=t=in:d={f},afade=t=out:st={d-f:.4f}:d={f}[a{k}]'); lab+=f'[v{k}][a{k}]'
fc.append(lab+f'concat=n={len(S)}:v=1:a=1[v][a]')
subprocess.run(['ffmpeg','-y','-v','error']+ins+['-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',out],check=True); print('DONE',out,flush=True)
