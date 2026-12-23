"""Fetch changes without discarding work or creating a merge commit."""
import subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()
def main():
    if not (ROOT/'.git').exists():sys.exit('Sync needs a Git clone. See cinema/README.md.')
    if git('branch','--show-current')!='main':sys.exit('Switch to main first. Your branch is unchanged.')
    if git('status','--porcelain'):sys.exit('Local edits or new files found. Preserve them in a branch before updating.')
    if git('remote','get-url','origin').removesuffix('.git') not in ['https://github.com/Thiha-Lynn/aric-ward-robot','git@github.com:Thiha-Lynn/aric-ward-robot']:
        sys.exit('Unexpected origin. Check the repository address.')
    old=git('rev-parse','HEAD')
    git('fetch','origin','main')
    new=git('rev-parse','FETCH_HEAD')
    if old!=new:
        if subprocess.run(['git','merge-base','--is-ancestor',old,new],cwd=ROOT).returncode:
            sys.exit('Local history differs. No merge or reset performed.')
        print(git('log','--oneline',old+'..'+new))
        git('merge','--ff-only',new)
    print('Synced',git('rev-parse','--short','HEAD'))
if __name__=='__main__':main()
