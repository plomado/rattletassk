"""Drop a disposable x86-64-v3 Linux guest after acknowledged writes.

Run with the static CLI, kernel with built-in virtio-blk/ext4, static BusyBox
and SeaBIOS directory. Requires cpio, mkfs.ext4 and QEMU. Only the guest loses
its cache. This test never mounts a host device or cuts host power.
"""
import os, re, shutil, subprocess as sp, sys, tempfile, time, selectors
from pathlib import Path

platform=Path(__file__).resolve().parents[1]/"tools/platform.sh"
cli, kernel, busybox, bios = [Path(x).resolve(strict=True) for x in sys.argv[1:5]]
# The guest exits only through termination by the parent. No shutdown hook.
init=r"""#!/bin/busybox sh
set -eu
/bin/busybox --install -s /bin
export PATH=/bin
mount -t proc proc /proc
mount -t sysfs sys /sys
mount -t devtmpfs dev /dev
exec </dev/ttyS0 >/dev/ttyS0 2>&1
echo GUEST
if grep -q phase=baseline /proc/cmdline; then
    if /bin/sh /platform.sh; then exit 1; fi
    echo REJECTED
    echo OBSERVED
    while :; do sleep 1; done
fi
/bin/sh /platform.sh
mount -t ext4 -o commit=600 /dev/vda /mnt
cd /mnt
if grep -q phase=write /proc/cmdline; then mkdir v1 v2; sync; fi
for v in 1 2; do
    if grep -q 'phase=write' /proc/cmdline; then
        cd "v$v"
        compact=
        if [ "$v" = 2 ]; then compact=--compact; fi
        /rt --by pat --request start init Photos $compact >/dev/null
        /rt --by pat --request keep note 'Retain disk until photo 183 opens twice.' >/dev/null
        head=$(/rt verify | cut -d' ' -f3)
        printf 'torn-last-event' >> project.jsonl
        /rt repair-tail --at "$head" >/dev/null
        /rt --by sam --request second note 'The second copy could not open photo 183.' >/dev/null
    else
        cd "v$v"
    fi
    printf 'torn-last-event' | cmp - project.jsonl.tail-*
    test "$(/rt verify | cut -d' ' -f2)" = 3
    /rt story > /story
    grep -F 'The second copy could not open photo 183.' /story >/dev/null
    echo "DIGEST $v $(sha256sum project.jsonl | cut -d' ' -f1)"
    cd ..
done
if grep -q 'phase=write' /proc/cmdline; then
    printf 'unsynced control' > control
else
    if test -e control; then echo CONTROL_VISIBLE; else echo CONTROL_ABSENT; fi
fi
echo OBSERVED
while :; do sleep 1; done
"""
def boot(phase):
    cpu='qemu64' if phase=='baseline' else 'Haswell-noTSX'
    args=['qemu-system-x86_64','-L',str(bios.parent/'qemu'),'-bios',str(bios/'bios-256k.bin'),
          '-nodefaults','-display','none','-serial','stdio','-nic','none','-no-reboot',
          '-m','384M','-cpu',cpu,'-accel','tcg','-kernel',str(kernel),'-initrd','ramdisk',
          '-append','console=ttyS0 loglevel=6 panic=1 mitigations=auto phase='+phase,
          '-drive','file=store.img,format=raw,if=virtio,cache=writeback']
    with sp.Popen(args,stdout=sp.PIPE,stderr=sp.STDOUT,bufsize=0) as p:
        out=b''
        try:
            with selectors.DefaultSelector() as sel:
                sel.register(p.stdout,selectors.EVENT_READ)
                deadline=time.monotonic()+45
                while b'OBSERVED' not in out:
                    if not sel.select(max(0,deadline-time.monotonic())):
                        raise RuntimeError(out.split(b'GUEST')[-1][:1250])
                    block=p.stdout.read(4096)
                    if not block:
                        raise RuntimeError(out.split(b'GUEST')[-1][:1250])
                    out+=block
        finally:
            p.kill()
            p.wait(timeout=10)
    print(phase, out.decode(errors='replace')[-450:],flush=True)
    if phase=='baseline' and (b'REJECTED' not in out or b'x86-64-v3' not in out):
        raise RuntimeError('Expected actionable rejection before running the binary')
    if phase=='recover' and b'CONTROL_ABSENT' not in out:
        raise RuntimeError('Unsynced marker survived. Guest cache-loss control inconclusive.')
    return re.findall(rb'DIGEST ([12]) ([a-f0-9]{64})',out)

with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    Path('bin').mkdir()
    for path in ('proc','sys','dev','mnt'):
        Path(path).mkdir()
    shutil.copy2(platform,'platform.sh')
    shutil.copy2(cli,'rt')
    shutil.copy2(busybox,'bin/busybox')
    Path('init').write_text(init)
    Path('init').chmod(0o755)
    with open('ramdisk','wb') as out:
        sp.run(['cpio','--quiet','-o','-H','newc','--owner=0:0'],stdout=out,check=True,
               input=b'bin\nbin/busybox\nplatform.sh\nrt\nproc\nsys\ndev\nmnt\ninit\n')
    sp.run(['mkfs.ext4','-q','-F','store.img','48M'],check=True)
    boot('baseline')
    a=boot('write')
    b=boot('recover')
    if a!=b or [x[0] for x in a]!=[b'1',b'2']:
        raise RuntimeError('Missing or changed log on remount')
    print('PASS two ext4 histories and exact repair fragments after abrupt guest loss')
