#!/usr/bin/env python3
"""Build a single-codec AppleALC for Intel Macs in a private temporary tree."""
import argparse, hashlib, plistlib, shutil, subprocess, tempfile, os
from pathlib import Path

ALC = 'ff01db21749271916d44605503499ceaa61d94b2'
SDK = '3f750085caa17ec3a7880f11c11bf4f48cd6a164'
LILU = 'e95df95d82e8b151047abf359ecd9c853755c59293e19dfcc3907da8fbd8cf89'
PIN = 'Contents/Info.plist'

def run(*args, **kw):
    subprocess.run(args, check=True, **kw)

def read(p):
    return plistlib.loads(p.read_bytes())

def require(ok, msg):
    if not ok:
        raise SystemExit(msg)

def checkout(name, rev, dest):
    run('git','init','-q',dest)
    run('git','-C',dest,'fetch','-q','--depth=1',
        'https://github.com/acidanthera/'+name+'.git',rev)
    run('git','-C',dest,'checkout','-q','--detach',rev)

def detect():
    def nodes(flag, name):
        try:
            return plistlib.loads(subprocess.check_output(
                ['/usr/sbin/ioreg','-a','-r',flag,name,'-d','1'])) or []
        except (OSError, ValueError, subprocess.SubprocessError, plistlib.InvalidFileException):
            return []
    ids = {n['IOHDACodecVendorID'] & 0xffffffff for n in nodes('-c','IOHDACodecDevice')
           if isinstance(n.get('IOHDACodecVendorID'),int)}
    layouts = set()
    for n in nodes('-n','HDEF'):
        x = n.get('alc-layout-id',n.get('layout-id'))
        if isinstance(x,bytes):
            x = int.from_bytes(x,'little')
        if isinstance(x,int):
            layouts.add(x)
    return ids, layouts

def choose(label, choices, hints, requested):
    if requested is None:
        print(label, ' '.join(map(str,sorted(choices))))
        default = next(iter(hints)) if len(hints)==1 else ''
        requested = input(f'Confirm {label} [{default}] > ').strip() or str(default)
    match = [k for k in choices if str(k).lower()==str(requested).lower()]
    require(len(match)==1,'Unknown or ambiguous '+label)
    return match[0]

def prepare(root, codec=None, layout=None):
    r = root/'Resources'
    vendors = read(r/'Vendors.plist')
    catalog = {}
    for p in r.iterdir():
        if p.is_dir() and p.name!='PinConfigs.kext':
            d = read(p/'Info.plist')
            catalog[p.name] = (vendors[d['Vendor']] << 16) | d['CodecID']
    ids, hints = detect()
    matches = {k for k,v in catalog.items() if v in ids}
    print('IORegistry candidates:', sorted(matches), 'HDEF layouts:', sorted(hints))
    name = choose('codec',catalog,matches,codec)
    folder = r/name
    info = read(folder/'Info.plist')
    files = info['Files']
    choices = {a['Id'] for a in files['Layouts']}
    layout = choose('layout',choices,hints & choices if matches=={name} else set(),layout)
    keep = {'Info.plist'}
    for key in ('Layouts','Platforms'):
        rows = [a for a in files[key] if a['Id']==layout]
        require(len(rows)==1,'Missing or ambiguous '+key)
        files[key] = rows
        path = rows[0]['Path'].split('.zlib')[0]
        require(Path(path).name==path and (folder/path).is_file(),'Missing '+path)
        keep.add(path)
        print(key,path,rows[0].get('Comment',''))
    pin = r/'PinConfigs.kext'/PIN
    data = read(pin)
    cfg = data['IOKitPersonalities']['as.vit9696.AppleALC']
    rows = [x for x in cfg['HDAConfigDefault'] if x.get('CodecID')==catalog[name]
            and x.get('LayoutID')==layout]
    require(len(rows)==1,'Expected one matching pin configuration. Stopping.')
    cfg['HDAConfigDefault'] = rows
    for other in catalog:
        if other!=name:
            shutil.rmtree(r/other)
    for p in folder.iterdir():
        if p.name not in keep:
            p.unlink()
    pin.write_bytes(plistlib.dumps(data))
    (folder/'Info.plist').write_bytes(plistlib.dumps(info))
    print(f'{name} 0x{catalog[name]:08X} layout {layout} | 1 codec, 1 layout, 1 platform, 1 pin configuration',flush=True)
    return name,layout,catalog[name]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--codec')
    parser.add_argument('--layout',type=int)
    args = parser.parse_args()
    os.environ.setdefault('DEVELOPER_DIR','/Applications/Xcode.app/Contents/Developer')
    with tempfile.TemporaryDirectory(prefix='alc-slim-') as tmp:
        root = Path(tmp)/'AppleALC'
        checkout('AppleALC',ALC,root)
        name,layout,cid = prepare(root,args.codec,args.layout)
        checkout('MacKernelSDK',SDK,root/'MacKernelSDK')
        archive = root/'Lilu.zip'
        run('curl','-fsSL','https://github.com/acidanthera/Lilu/releases/download/1.7.2/Lilu-1.7.2-DEBUG.zip','-o',archive)
        require(hashlib.sha256(archive.read_bytes()).hexdigest()==LILU,'Lilu checksum mismatch')
        run('unzip','-q',archive,'Lilu.kext/*',cwd=root)
        run('xcodebuild','-quiet','-configuration','Release','-arch','x86_64',
            'CODE_SIGNING_ALLOWED=NO','SYMROOT='+str(root/'build'),cwd=root)
        kext = root/'build/Release/AppleALC.kext'
        require((kext/'Contents/MacOS/AppleALC').is_file(),'Build output missing')
        result = read(kext/PIN)['IOKitPersonalities']['as.vit9696.AppleALC']['HDAConfigDefault']
        require([(row['CodecID'],row['LayoutID']) for row in result]==[(cid,layout)],
                'Unexpected pin configuration in compiled kext')
        print('Verified final Info.plist:', result[0].get('Codec',name), 'layout',layout)
        out = Path(tempfile.mkdtemp(prefix=f'{name}-layout{layout}-',dir=str(Path.cwd())))
        shutil.copytree(kext,out/'AppleALC.kext',symlinks=True)
        info = out/'AppleALC.kext'/PIN
        original = read(info)
        version = original['CFBundleVersion']
        vendor = read(root/'Resources'/name/'Info.plist')['Vendor']
        description = f'{vendor} {name} only (0x{cid:08X}) - Layout ID {layout} only'
        run('/usr/bin/plutil','-insert','AppleALCSlimDescription','-string',description,info)
        require(read(info)==dict(original, AppleALCSlimDescription=description),
                'Unexpected changes to Info.plist')
        print(description)
        (out/'BUILD.txt').write_text(f'AppleALC {version} x86_64\n{name} 0x{cid:08X} layout {layout}\nAppleALC {ALC}\nMacKernelSDK {SDK}\nLilu 1.7.2 DEBUG (build dependency)\n')
        run('/usr/bin/zip','-qr',f'AppleALC-{version}-{name}-layout{layout}.zip',
            'AppleALC.kext','BUILD.txt',cwd=out)
        print('Saved',out,'— no EFI changes.')

if __name__=='__main__':
    main()
