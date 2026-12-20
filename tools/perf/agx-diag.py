"""Generate an offline-only diagnostic variant from the pinned AGX source."""
from hashlib import sha256
from pathlib import Path
import sys

data = Path(sys.argv[1]).read_bytes()
if sha256(data).hexdigest() != 'cde32017f884470674e32bc154724ab4b4c94f46a4e250130ddef5f97090b04a':
    raise SystemExit('unexpected agx_drv.c')
src = data.decode()
# Keep only categories. Scheduler callbacks run in a different task.
src = src.replace('struct agx_job {', '''static const char *j210_client(void)
{
    char comm[TASK_COMM_LEN];

    get_task_comm(comm, current->group_leader);
    if (!strcmp(comm, "Xorg"))
        return "xorg";
    if (!strncmp(comm, "python3", 7))
        return "python";
    return "other";
}

struct agx_job {
    const char *j210_client;''')
src = src.replace('jobs[i]->stream = streams[i];',
                  'jobs[i]->j210_client = j210_client();\n\t\tjobs[i]->stream = streams[i];')
for name, mark in [('agx_run_job', 'first_dispatch'), ('agx_timedout_job', 'timeout')]:
    start = src.index(name + '(struct drm_sched_job *sj)\n{')
    pos = src.index('\n\tif (job->render)' if name == 'agx_run_job' else '\n\tagx_fw_timeout(', start)
    src = src[:pos] + '''
    pr_info_once("j210-agx ''' + mark + ''' client=%s kind=%s\\n",
                 to_job(sj)->j210_client, to_job(sj)->render ? "render" : "compute");
''' + src[pos:]
if src.count('j210-agx ') != 2 or src.count('j210_client = j210_client();') != 1:
    raise SystemExit('missing instrumentation')
with Path(sys.argv[2]).open('x') as out:
    out.write(src)
