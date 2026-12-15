import hashlib,json,platform,shutil,subprocess,tempfile,struct,sys
from pathlib import Path
M=2**32-1
SRC='https://raw.githubusercontent.com/DEShawResearch/random123/main/tests/kat_vectors'
def philox(c,k):
 a,b,d,e=c;u,v=k
 for _ in range(10):
  x=a*0xd2511f53;y=d*0xcd9e8d57;a,b,d,e=(y>>32)^b^u,y&M,(x>>32)^e^v,x&M;u=(u+0x9e3779b9)&M;v=(v+0xbb67ae85)&M
 return a,b,d,e
def threefry(c,k):
 ks=(*k,0x1bd11bda^k[0]^k[1]);x=(c[0]+ks[0])&M;y=(c[1]+ks[1])&M
 for r in range(20):
  x=(x+y)&M;n=(13,15,26,6,17,29,16,24)[r%8];y=(((y<<n)|(y>>(32-n)))&M)^x
  if (r+1)%4==0:j=(r+1)//4;x=(x+ks[j%3])&M;y=(y+ks[(j+1)%3]+j)&M
 return x,y
def words(s):return tuple(int(x,16) for x in s.split())
def run():
 ph=[('0 0 0 0 0 0','6627e8d5 e169c58d bc57ac4c 9b00dbd8'),('ffffffff '*6,'408f276d 41c83b0e a20bc7c6 6d5451fd'),('243f6a88 85a308d3 13198a2e 03707344 a4093822 299f31d0','d16cfe09 94fdcceb 5001e420 24126ea1')]
 th=[('0 0 0 0','6b200159 99ba4efe'),('ffffffff '*4,'1cb996fc bb002be7'),('243f6a88 85a308d3 13198a2e 03707344','c4923a9c 483df7a0')]
 kats=[philox(words(a)[:4],words(a)[4:])==words(b) for a,b in ph]+[threefry(words(a)[:2],words(a)[2:])==words(b) for a,b in th]
 cases=[struct.unpack('>6I',hashlib.sha256(f'p03-b2.2:{i}'.encode()).digest()[:24]) for i in range(10000)]
 cases += [words(a) for a,b in ph]+[(w[0],w[1],0,0,w[2],w[3]) for a,b in th for w in [words(a)]]
 data=''.join(' '.join(f'{x:08x}' for x in a)+'\n' for a in cases).encode()
 expected=''.join(' '.join(f'{x:08x}' for x in (*philox(a[:4],a[4:]),*threefry(a[:2],a[4:])))+'\n' for a in cases).encode()
 r=[]
 with tempfile.TemporaryDirectory() as td:
  for cc in ('gcc','clang'):
   if not shutil.which(cc):r.append({'compiler':cc,'status':'BLOCKED'});continue
   for opt in ('-O0','-O3'):
    exe=Path(td)/'test';subprocess.run([cc,'-std=c11','-Wall','-Wextra','-Werror',opt,str(Path(__file__).with_suffix('.c')),'-o',str(exe)],check=True)
    actual=subprocess.check_output([str(exe)],input=data);diff=sum(x!=y for x,y in zip(actual.splitlines(),expected.splitlines()))+abs(len(actual.splitlines())-len(expected.splitlines()))
    r.append({'compiler':subprocess.check_output([cc,'--version'],text=True).splitlines()[0],'opt':opt,'cases':len(cases),'mismatches':diff,'sha256':hashlib.sha256(actual).hexdigest()})
 return {'reference':SRC,'KAT_pass':sum(kats),'KAT_count':len(kats),'expected_sha256':hashlib.sha256(expected).hexdigest(),'runs':r,'environment':platform.platform(),'python':sys.version,'scope':'Raw block words only. No D3 of addressing/distributions/state, no Nim.'}
if __name__=='__main__':print(json.dumps(run(),indent=2))
