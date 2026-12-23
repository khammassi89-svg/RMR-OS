import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
B='https://d8j0ntlcm91z4.cloudfront.net/user_3LymwXbtriRzlOfRt7k5iDFYQVE/hf_20261223_'
J={k:v for k,v in (x.split('=') for x in sys.argv[1:])}
def g(kv): 
    r=subprocess.run(['curl','-sSf','-o',f'assets/hf_images/{kv[0]}.png',B+kv[1]+'.png']);return kv[0],r.returncode
print(list(ThreadPoolExecutor(8).map(g,J.items())))
