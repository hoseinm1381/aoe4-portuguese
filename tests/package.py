"""Read a local, unencrypted SGA 11. Verify runtime files against the build inputs."""
from pathlib import Path
import hashlib,struct,zlib,sys
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'mod/Portuguese/assets'
p=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'output/editor-build/extension/Portuguese/Portuguese.sga'
data=p.read_bytes()
assert data[:12]==b'_ARCHIVE\x0b\0\0\0'
assert data[12:140].decode('utf-16le').rstrip('\0')==ET.parse(A/'attrib/Portuguese.xml').getroot().get('guid')
header,hs,start,size=struct.unpack_from('<QIQI',data,140)
assert header+hs<=len(data) and start+size<=len(data)
_,_,dirs,n,files,m,names,ns=struct.unpack_from('<8I',data,header)
def string(at):
    s=header+names+at
    return data[s:data.index(b'\0',s,header+hs)].decode().replace('\\','/').lower()
members={}
for i in range(n):
    di,_,_,a,b=struct.unpack_from('<5I',data,header+dirs+20*i)
    assert a<=b<=m
    for j in range(a,b):
        name,_,pos,packed,raw,_,codec,_=struct.unpack_from('<2IQ2I2BI',data,header+files+30*j)
        path=(string(di)+'/'+string(name)).lstrip('/')
        assert path not in members and pos+packed<=size and packed>0,path
        block=data[start+pos:start+pos+packed]
        if codec in (1,2):block=zlib.decompress(block)
        elif codec==3:
            import brotli
            block=brotli.decompress(block)
        else:assert codec==0,codec
        assert len(block)==raw,path
        members[path]=block
def normalize(x):return x.decode('utf-8-sig').replace('\r\n','\n').strip()
for path in (A/'scar').rglob('*.scar'):
    key=path.relative_to(A).as_posix().lower()
    assert normalize(members[key])==normalize(path.read_bytes()),key
for path in (A/'attrib/instances').rglob('*.xml'):
    key='attrib/'+path.relative_to(A/'attrib/instances').with_suffix('.rgd').as_posix().lower()
    assert key in members,key
for path in (A/'ui/icons').rglob('*.png'):
    key=path.relative_to(A).with_suffix('.rrtex').as_posix().lower()
    assert key in members,key
for key in ('mod.bin','scar/winconditions/portuguese.bin','en/en.ucs','es/es.ucs'):assert key in members,key
print('Verified',len(members),'archive files including all scripts, compiled instance paths, icons, mode and locales')
print('SHA256',hashlib.sha256(data).hexdigest())

