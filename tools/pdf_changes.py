"""Compare changed, previously tracked PDF fixtures. No contents or paths in CI."""
import os
import re
import subprocess
from trazo.documents import compare

base=os.environ.get("BASE_SHA","")
if not re.fullmatch("[a-f0-9]{40}",base) or base=="0"*40:
    print("No parent revision selected.")
    raise SystemExit(0)


def git(*args):
    return subprocess.check_output(["git",*args],stderr=subprocess.DEVNULL)


failed=False
count=0
for raw in git("diff","--no-renames","--name-only","--diff-filter=M","-z",base,"HEAD","--").split(b"\0"):
    if not raw.lower().endswith(b".pdf"):
        continue
    name=raw.decode("utf-8")
    count+=1
    refs=[rev+":"+name for rev in (base,"HEAD")]
    if any(int(git("cat-file","-s",ref))>33554432 for ref in refs):
        raise SystemExit("Review required. PDF over 32 MiB.")
    result=compare(*(git("cat-file","blob",ref) for ref in refs))
    print("PDF",count,result)
    failed|=not result["passed"]
print("Modified PDF files:",count)
raise SystemExit(1 if failed else 0)
