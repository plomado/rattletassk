"""Follow the help for commands that run outside one-shot agent mode."""
import json, re, subprocess as sp, sys, tempfile
from pathlib import Path

exe = Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as d:
    def run(*args, stdin='', status=0):
        result = sp.run([exe, *args], cwd=d, text=True, input=stdin,
                        capture_output=True, timeout=10)
        assert result.returncode == status, (args, result)
        return result

    log = Path(d)/'project.jsonl'
    for initialized in (False, True):
        if initialized:
            run('--by', 'pat', 'init', 'Keep both drives')
        before = log.read_bytes() if initialized else None
        for command, operand in (('worker', ['sky']), ('session', [])):
            usage = 'Usage: rattletassk ' + command + (' LABEL' if operand else '')
            for opts in ([], ['--agent', 'pat'], ['--by', 'pat'],
                         ['--agent', 'pat', '--at', 'root', '--request', 'help']):
                for flag in ('-h', '--help'):
                    reply = run(*opts, command, flag)
                    assert not reply.stderr and reply.stdout.splitlines()[0] == usage
                    if 'Put --agent NAME first' in reply.stdout:
                        print('FAIL', command, 'help recommends a rejected --agent prefix')
                        sys.exit(1)
                    if opts:
                        assert 'without' in reply.stdout
                        for option in ('--agent','--by','--at','--task-at','--request'):
                            assert option in reply.stdout
                        denied = run(*opts, command, *operand, status=1)
                        assert not denied.stdout and denied.stderr
                        if opts[0] == '--agent':
                            assert json.loads(denied.stderr)['code'] == 'invalid'
            if operand:
                assert re.fullmatch(r'sky\.[a-f0-9]{32}\n', run(command, *operand).stdout)
            else:
                ack = run(command, stdin='["receipts","rows"]\n')
                assert json.loads(ack.stdout) == {'receipts': 'rows'}
        claim = run('--agent', 'pat', 'claim', '-h').stdout
        assert 'Put --agent NAME first' in claim and '--at HEAD --request KEY' in claim
        assert re.fullmatch(r'--help\.[a-f0-9]{32}\n', run('worker', '--', '--help').stdout)
        assert (log.read_bytes() if log.exists() else None) == before
print('PASS standalone worker and session instructions, exit status, guard advice and unchanged logs')
