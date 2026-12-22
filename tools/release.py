"""Plan or inspect a manual release using only the project's existing event log."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp

ROOT = Path(__file__).resolve().parents[1]
STEPS = {
    'scope': ('Choose the release boundary and document the upgrade',
              'Identify the commits users will receive. Confirm VERSION, changelog, supported platform, older readers, data migration and a rollback path before compiling.'),
    'build': ('Build the exact candidate with both compilers',
              'Record the source commit and compiler versions. The proved Rattle build and the Rust comparison must both report the candidate version. Record each binary digest.'),
    'verify': ('Check handoff, contention and compatibility on disposable projects',
               'Run both test suites and the examples. Compare old and new readers on the same v1 data, check compact export and tail repair, and record failed attempts and remaining limits.'),
    'package': ('Verify a clean install of the Linux archive',
                'Include notices, usage, the candidate commit and examples. Extract into a fresh folder, check every checksum, rerun the packaged CLI and record the archive digest and byte count.'),
    'publish': ('Publish the exact verified candidate and confirm the download',
                'After authorization, check the immutable version tag against the candidate commit. Record the release URL and verify a fresh download against the tested archive digest. Leave this open if only a local build exists.'),
}

def run(cli, *args):
    p = sp.run([cli,*args], text=True, capture_output=True, timeout=60)
    if p.returncode:
        raise SystemExit(p.stderr.strip() or 'CLI failed. Inspect the log before retrying.')
    return p.stdout

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['plan','status','ready'])
    parser.add_argument('version')
    parser.add_argument('--at')
    parser.add_argument('--agent')
    args = parser.parse_args()
    version = args.version
    if not re.fullmatch(r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)',version):
        parser.error('use a version such as 0.3.0')
    # Look up a bare command before changing directories for the help probe.
    requested = os.environ.get('RATTLETASSK',str(ROOT/'bin/rattletassk'))
    found = shutil.which(requested)
    if not found:
        raise SystemExit(f'Cannot run {requested!r}. Set RATTLETASSK to the verified executable path.')
    cli = Path(found).resolve(strict=True)
    os.environ['RATTLETASSK'] = str(cli)
    events = [json.loads(x) for x in run(cli,'read').rstrip('\n').split('\n')]
    head = events[-1]['id']
    by_request = {e['request']:e for e in events}
    tasks = {}
    if args.action == 'plan' and (not args.agent or not args.at or args.at != head):
        parser.error('plan requires --agent and --at with the exact head you reviewed')
    # An interrupted plan can be resumed by another worker. A reserved key
    # alone cannot identify the work, even if the version prefix matches.
    missing = []
    for key,(title,check) in STEPS.items():
        request = f'release.{version}.{key}.plan'
        title = f'v{version} / {title}'
        event = by_request.get(request)
        if event is None:
            missing.append((key,request,title,check))
            continue
        if event['event'] != 'create' or event['text'] != f'{title}\nAcceptance: {check}':
            raise SystemExit(f'Release task conflict at {request}. Stop publication. '
                             'Check the original event with rattletassk read and keep the log intact.')
        tasks[key] = event['task']

    # Preflight every occupied key before filling any gap. Each subsequent
    # append still checks the exact predecessor against concurrent changes.
    if args.action == 'plan':
        for key,request,title,check in missing:
            event = json.loads(run(cli,'--agent',args.agent,'--at',head,'--request',request,
                                   'create',title,check))
            head = event['id']
            tasks[key] = event['task']
    # Pin both reads to the same snapshot. Do not bless a concurrent change.
    state = json.loads(run(cli,'--at',head,'list','--json'))
    index = {t['task']:t for t in state['tasks']}
    print(f'v{version}  head {head}')
    pending = []
    for key in STEPS:
        t = index.get(tasks.get(key),{})
        status = t.get('status','missing')
        print(f"{key:<9} {status:<8} {t.get('task','-')} {t.get('owner','')}")
        if status != 'done' and key != 'publish':
            pending.append(key)
    if args.action == 'ready':
        from improve import blockers
        import guard
        try:
            unresolved = blockers(events)
        except (ValueError,OSError) as exc:
            raise SystemExit(str(exc))
        if unresolved:
            raise SystemExit('Unverified improvements: '+', '.join(unresolved))
        if 'publish' not in tasks:
            raise SystemExit('Missing publish task. Review the current head and resume plan before publication.')
        if pending:
            raise SystemExit('Pending before publication: '+', '.join(pending))
        if (ROOT/'VERSION').read_text().strip()!=version or run(cli,'--version').strip()!=f'rattletassk {version}':
            raise SystemExit('Candidate version mismatch')
        try:
            print(guard.first_use(cli))
        except (ValueError,OSError,sp.SubprocessError) as exc:
            raise SystemExit(str(exc))
        run(cli,'--at',head,'list','--json')
        print('Prerequisites recorded. Review the evidence and tag target before publication.')

if __name__=='__main__':
    main()
