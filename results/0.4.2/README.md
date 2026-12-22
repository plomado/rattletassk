# Rattletassk 0.4.2

[Post-release audit and workarounds](audit.md)

[Published release](https://github.com/plomado/rattletassk/releases/tag/v0.4.2) · [Publication run](https://github.com/plomado/rattletassk/actions/runs/51062178787) · [Download receipt](../../project.jsonl#L566)

The tag points to the checked source. Fresh downloads of the archive and checksum matched the original files byte for byte. Both clean installs and historical upgrades passed again on those downloaded bytes. Commit cb92669 removed the one-time publisher.

[Source 0bec5e1](https://github.com/plomado/rattletassk/tree/0bec5e13ae541f914a0a592d546d94b145205289) · [Source manifest](SOURCE.sha256) · [Archive checksum](rattletassk-0.4.2-linux-x86_64.tar.gz.sha256) · [Build output](checks.log) · [Release tasks](../../project.jsonl#L545-L549)

On 0.4.1, an unreadable login could let a worker complete a task owned by `local`. An invalid command argument could abort the process. Both builds now refuse those inputs without changing the log. A worker can supply an explicit name or correct the argument at the reported position. [Upgrade and rollback](../../CHANGELOG.md#before-switching-builds) require no conversion between 0.4.1 and 0.4.2.

The first package sent readers to a different download. [The replacement](../../project.jsonl#L557-L564) passed the extracted guide check. A fresh reader ran all seven requests, saw the update and completion after H3, and verified five events. Two offline Ubuntu Base installations under uid 1000 without Python reopened the same two-event practice file, including one run with 0.2.0 first on PATH.

Both compiler outputs passed the 0.2.0 and 0.3.0 upgrade exercises, the ownership matrix and interrupted repair. After SIGKILL during complete and partial writes, five waiters and the retry produced one durable claim. A process kill cannot establish physical power-loss safety. The [three user observations](../../project.jsonl#L424-L426) remain open.
