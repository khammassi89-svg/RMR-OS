"""putup.py <upload_id> <file> <content-type> : PUT a file to the presigned Upload-Post staging URL found in this session's transcript"""
import sys,glob,re,subprocess
i,f,ct=sys.argv[1:];t=''.join(open(x,errors='ignore').read() for x in glob.glob('/root/.claude/projects/-home-user-RMR-OS/*.jsonl'))
u=re.findall(r'https://[^"\\ ]*mcp-ingest/[^"\\ ]*'+i+r'[^"\\ ]*',t)[-1].replace('\\u0026','&')
print(subprocess.run(['curl','-s','-o','/dev/null','-w','%{http_code}','-X','PUT','-H','Content-Type: '+ct,'--data-binary','@'+f,u],capture_output=True,text=True).stdout)
