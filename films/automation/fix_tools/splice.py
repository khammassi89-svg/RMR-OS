"""splice.py <project> <hf|hf-v> <old.mp4> <out.mp4> <segs.json>
segs: [["old",a,b],["new",a,b],...] in film order; "old" = seconds of the old render kept, "new" = seconds of the NEW timeline rendered now.
Patches are kept in renders/sp_<comp>_*.mp4 (delete to render again)."""
import json,os,shutil,subprocess,sys
P,comp,old,out,sj=sys.argv[1:6]; S=json.load(open(sj)); os.chdir(P); F=30; q=lambda t:round(t*F)/F
env=dict(os.environ,CHROME='/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell',HYPERFRAMES_PUPPETEER_CORE='/opt/node22/lib/node_modules/puppeteer-core')
T=f'renders/pc_{comp}'; os.makedirs(T,exist_ok=True); vl=[]; al=[]
def ff(*a): subprocess.run(['ffmpeg','-nostdin','-y','-v','error',*a],check=True)
for k,(t,a,b) in enumerate(S):
    a,b=q(a),q(b); d=b-a; n=round(d*F); v=f'{T}/{k:02d}.mp4'; w=f'{T}/{k:02d}.wav'
    if n<=0: continue
    if t=='new':
        p=os.path.abspath(f'renders/sp_{comp}_{a:.3f}-{b:.3f}.mp4')
        if not os.path.exists(p):
            subprocess.run(['npx','--yes','hyperframes@0.10.36','render','-w','3','-q','delivery','--start',f'{a:.6f}','--end',f'{b:.6f}','-o',p],cwd=comp,env=env,check=True,stdout=open(f'renders/sp_{comp}.log','a'),stderr=subprocess.STDOUT)
        print('rendered',round(a,2),round(b,2),flush=True); src,ss=p,0
    else: src,ss=old,a
    X=8   # frames of dissolve between the old render and a patch, at both ends
    if not os.path.exists(v):
        if t=='new' and n>60:
            I=['-i',p]; g='[0:v]fps=30,format=yuv420p,setsar=1[b]'; L='b'; m=1
            if k and S[k-1][0]=='old': I+=['-ss',f'{max(0,q(S[k-1][2])-.004):.4f}','-t','1','-i',old]; g+=f';[{m}:v]fps=30,trim=end_frame={X},format=yuva420p,setsar=1,fade=t=out:s=0:n={X}:alpha=1[x];[{L}][x]overlay=eof_action=pass[c]'; L='c'; m+=1
            if k+1<len(S) and S[k+1][0]=='old': I+=['-ss',f'{max(0,q(S[k+1][1])-X/F-.004):.4f}','-t','1','-i',old]; g+=f';[{m}:v]fps=30,trim=end_frame={X},format=yuva420p,setsar=1,fade=t=in:s=0:n={X}:alpha=1,setpts=PTS+{(n-X)/F:.5f}/TB[y];[{L}][y]overlay=eof_action=repeat[d]'; L='d'
            ff(*I,'-filter_complex',g,'-map',f'[{L}]','-frames:v',str(n),'-an','-pix_fmt','yuv420p','-threads','3','-c:v','libx264','-crf','16','-preset','veryfast','-bf','2','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','30000',v+'.t.mp4')
        else: ff('-ss',f'{max(0,ss-.004):.4f}','-i',src,'-frames:v',str(n),'-an','-vf','fps=30,format=yuv420p,setsar=1','-threads','3','-c:v','libx264','-crf','16','-preset','veryfast','-bf','2','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','30000',v+'.t.mp4')
        os.replace(v+'.t.mp4',v)
    ff('-ss',f'{ss:.4f}','-t',f'{d+.2:.4f}','-i',src,'-vn','-af',f'aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={d+.1:.4f},atrim=end_sample={n*1600},afade=t=in:d=0.012,afade=t=out:st={d-.012:.4f}:d=0.012','-c:a','pcm_s16le',w)
    vl.append(f"file '{os.path.abspath(v)}'"); al.append(f"file '{os.path.abspath(w)}'")
open(T+'/v.txt','w').write('\n'.join(vl)); open(T+'/a.txt','w').write('\n'.join(al))
ff('-f','concat','-safe','0','-i',T+'/v.txt','-f','concat','-safe','0','-i',T+'/a.txt','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',out)
shutil.rmtree(T); print('DONE',out,flush=True)
