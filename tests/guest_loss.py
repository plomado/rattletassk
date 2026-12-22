"""Drop a disposable x86-64-v3 Linux guest after acknowledged writes.

Run with the static CLI, kernel with built-in virtio-blk/ext4, static BusyBox
and SeaBIOS directory. Requires a static C toolchain, cpio, mkfs.ext4 and QEMU. Only the guest loses
its cache. This test never mounts a host device or cuts host power.
"""
import os, re, shutil, subprocess as sp, sys, tempfile, time, selectors
from pathlib import Path

repo=Path(__file__).resolve().parents[1]
platform=repo/"tools/platform.sh"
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
# Start each case from a durable acknowledged prefix. The two barrier cases
# kill the child at syscall exit before it can deliver any receipt.
append() {
    /rt --by sam --at "$base" --request once note 'Do not erase card nine.'
}
for v in 1 2; do
    if grep -q phase=write /proc/cmdline; then
        for point in split dirty synced repair; do
            mkdir "$point$v"
            cp "v$v/project.jsonl" "$point$v/project.jsonl"
        done
    fi
done
if grep -q phase=write /proc/cmdline; then
    sync
    for v in 1 2; do
        cd "split$v"
        base=$(/rt verify | cut -d' ' -f3)
        /cut write 117 /rt --by sam --at "$base" --request once note 'Do not erase card nine.' > /receipt
        test ! -s /receipt
        tail -c 117 project.jsonl > fragment
        cd "../repair$v"
        printf 'partial record' >> project.jsonl
        sync
        /cut truncate 0 /rt repair-tail --at "$base" > /receipt
        test ! -s /receipt
        cd "../synced$v"
        /cut 2 0 /rt --by sam --at "$base" --request once note 'Do not erase card nine.' > /receipt
        test ! -s /receipt
        echo "SYNCED $v $(sha256sum project.jsonl | cut -d' ' -f1)"
        cd ..
    done
    # No more syncs. Kill each writer before its first barrier, then drop the guest.
    for v in 1 2; do
        cd "dirty$v"
        base=$(/rt verify | cut -d' ' -f3)
        /cut write 0 /rt --by sam --at "$base" --request once note 'Do not erase card nine.' > /receipt
        test ! -s /receipt
        test "$(/rt verify | cut -d' ' -f2)" = 4
        cd ..
    done
else
    for v in 1 2; do
        cd "v$v"
        base=$(/rt verify | cut -d' ' -f3)
        cd ..
        for point in split repair synced dirty; do
            cd "$point$v"
            prefix="../v$v/project.jsonl"
            case "$point" in
                split)
                    test "$(wc -c < fragment)" -eq 117
                    if /rt verify >/dev/null 2>&1; then exit 1; fi
                    if append >/dev/null 2>&1; then exit 1; fi
                    /rt repair-tail --at "$base" >/dev/null
                    cmp fragment project.jsonl.tail-*
                    cmp "$prefix" project.jsonl ;;
                repair)
                    printf 'partial record' | cmp - project.jsonl.tail-*
                    if ! /rt verify >/dev/null 2>&1; then /rt repair-tail --at "$base" >/dev/null; fi
                    cmp "$prefix" project.jsonl ;;
                synced)
                    test "$(/rt verify | cut -d' ' -f2)" = 4
                    echo "SYNCED $v $(sha256sum project.jsonl | cut -d' ' -f1)" ;;
                dirty)
                    if ! /rt verify >/dev/null 2>&1; then /rt repair-tail --at "$base" >/dev/null; fi
                    echo "REPLAY $v $(/rt verify)" ;;
            esac
            head -c "$(wc -c < "$prefix")" project.jsonl | cmp - "$prefix"
            append > /first
            append > /second
            cmp /first /second
            test "$(/rt verify | cut -d' ' -f2)" = 4
            test "$(grep -c '"request":"once"' project.jsonl)" = 1
            cd ..
        done
    done
fi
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
                        raise RuntimeError(out.split(b'GUEST')[-1][:1850])
                    block=p.stdout.read(4096)
                    if not block:
                        raise RuntimeError(out.split(b'GUEST')[-1][:1850])
                    out+=block
        finally:
            p.kill()
            p.wait(timeout=10)
    print(phase, out.decode(errors='replace')[-800:],flush=True)
    if phase=='baseline' and (b'REJECTED' not in out or b'x86-64-v3' not in out):
        raise RuntimeError('Expected actionable rejection before running the binary')
    if phase=='recover' and b'CONTROL_ABSENT' not in out:
        raise RuntimeError('Unsynced marker survived. Guest cache-loss control inconclusive.')
    return re.findall(rb'(DIGEST|SYNCED) ([12]) ([a-f0-9]{64})',out)

with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    Path('bin').mkdir()
    for path in ('proc','sys','dev','mnt'):
        Path(path).mkdir()
    shutil.copy2(platform,'platform.sh')
    shutil.copy2(cli,'rt')
    sp.run(['cc','-static','-o','cut',repo/'tests/cut.c'],check=True)
    shutil.copy2(busybox,'bin/busybox')
    Path('init').write_text(init)
    Path('init').chmod(0o755)
    with open('ramdisk','wb') as out:
        sp.run(['cpio','--quiet','-o','-H','newc','--owner=0:0'],stdout=out,check=True,
               input=b'bin\nbin/busybox\ncut\nplatform.sh\nrt\nproc\nsys\ndev\nmnt\ninit\n')
    sp.run(['mkfs.ext4','-q','-F','store.img','48M'],check=True)
    boot('baseline')
    a=boot('write')
    b=boot('recover')
    if a!=b or [(x[0],x[1]) for x in a]!=[(k,v) for k in (b'DIGEST',b'SYNCED') for v in (b'1',b'2')]:
        raise RuntimeError('Missing or changed log on remount')
    print('PASS two ext4 histories, eight interrupted workers, exact fragments and one retry per key after guest loss')
