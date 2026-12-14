"""Read selected XML directly from the installed ReferenceAttributes v10 archive."""
import ctypes, os, struct, zlib, re
from pathlib import Path
from xml.etree import ElementTree as ET
from functools import lru_cache
from copy import deepcopy
ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT/'mod/Portuguese/assets'
GUID = ET.parse(ASSETS/'attrib/Portuguese.xml').getroot().get('guid')
GAME = Path(os.environ.get('AOE4_EDITOR_ROOT','E:/Games/steamapps/common/Age of Empires IV'))
archive = GAME/'cardinal/archives/ReferenceAttributes.sga'
records, stems, created, sources = {}, {}, {}, {}
with archive.open('rb') as stream:
    assert stream.read(12)==b'_ARCHIVE\x0a\0\0\0'
    _,pos,size,offset,*_ = struct.unpack('<128sQI QI 2I256s',stream.read(416))
    stream.seek(pos)
    header=stream.read(size)
    _,_,di,dc,fi,fc,ni,nc=struct.unpack_from('<8I',header)
    def name(i):
        return header[ni+i:header.index(b'\0',ni+i,ni+nc)].decode()
    for i in range(dc):
        directory,_,_,start,end=struct.unpack_from('<5I',header,di+i*20)
        assert end<=fc
        folder=name(directory)
        if not folder.startswith('instances\\'): continue
        for j in range(start,end):
            fn,_,p,l,u,_,kind,_=struct.unpack_from('<2IQ2I2BI',header,fi+j*30)
            path=(folder+'\\'+name(fn))[10:].removesuffix('.xml')
            records[path]=(offset+p,l,u,kind)
            stems.setdefault((path.split('\\')[0],path.split('\\')[-1]),[]).append(path)

def resolve(cat, key):
    key=key.replace('/','\\').removeprefix('instances\\').removesuffix('.xml')
    if key in records: return key
    matches=stems.get((cat,key),[])
    if len(matches)!=1: raise KeyError((cat,key,matches))
    return matches[0]

@lru_cache(256)
def raw(key):
    pos,size,count,kind=records[key]
    with archive.open('rb') as f:
        f.seek(pos)
        data=f.read(size)
    if kind==3:
        try:
            import brotli
            data=brotli.decompress(data)
        except ImportError:
            dll=Path(os.environ.get('BROTLI_DLL','C:/Program Files/Git/mingw64/bin/libbrotlidec.dll'))
            with os.add_dll_directory(str(dll.parent)):
                buf=ctypes.create_string_buffer(count)
                n=ctypes.c_size_t(count)
                if ctypes.CDLL(str(dll)).BrotliDecoderDecompress(size,data,ctypes.byref(n),buf)!=1:
                    raise ValueError(key)
                data=buf.raw
    elif kind in (1,2): data=zlib.decompress(data)
    elif kind!=0: raise ValueError(kind)
    assert len(data)==count
    return data

def load(cat,key):
    return ET.fromstring(raw(resolve(cat,key)))

def ref(cat,stem):
    return cat+'\\portuguese\\'+stem

def clone(cat,donor,stem):
    key=(cat,stem)
    path=resolve(cat,donor)
    if key in sources and sources[key]!=path: raise ValueError(key)
    if key not in created:
        sources[key]=path
        created[key]=load(cat,path)
    return created[key]

def branches(root):
    return [root]+root.findall('variant')

def ext(branch,kind):
    return next((e for e in branch.findall('./list/template_reference') if e.get('value','').endswith('\\'+kind)),None)

def lineage(cat,path):
    seen=set()
    while path and path not in seen:
        seen.add(path)
        root=load(cat,path)
        yield root
        parent=root.find("./instance_reference[@name='parent_pbg']")
        path=parent.get('value') if parent is not None else None

def replace_ext(branch,part):
    group=branch.find("./list[@name='extensions']")
    if group is None:
        group=ET.Element('list',name='extensions')
        branch.insert(0,group)
    old=ext(branch,part.get('value').split('\\')[-1])
    item=deepcopy(part)
    if old is not None:
        group.remove(old)
        for key in ('List.ItemID','List.ParentItemID','List.ListAction'):
            item.attrib.pop(key,None)
            if key in old.attrib: item.set(key,old.get(key))
    else:
        item.attrib.pop('List.ListAction',None)
        item.set('List.ParentItemID',item.get('List.ItemID'))
    item.set('overrideParent','True')
    group.append(item)
    return item

