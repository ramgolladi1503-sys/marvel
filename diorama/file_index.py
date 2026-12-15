"""List changed files and their roles relative to the private baseline."""
from pathlib import Path
import subprocess
R=Path(__file__).resolve().parents[1]
def git(*args):return subprocess.check_output(['git',*args],cwd=R).decode().splitlines()
paths=sorted(set(git('diff','--name-only','7c48b98')+git('ls-files','--others','--exclude-standard')))
def why(p):
 if p.startswith('assets/dioramas/'):
  if p.endswith('.blend'):return 'Editable Blender scene'
  if p.endswith('.glb'):return 'Transform-baked WebGL geometry'
  if p.endswith('.png'):return 'Rendered Cycles view'
  return 'Render, camera or geometry provenance'
 if p.startswith('assets/preproduction/'):return 'Original source-linked study geometry or material'
 if p.startswith('docs/preproduction/screens/'):return 'Screen composition or browser capture'
 if p.startswith('docs/preproduction/events/'):return 'Source-event camera evidence'
 if p.startswith('docs/preproduction/transitions/'):return 'Proposed navigation strip'
 if p.startswith('docs/preproduction/qa/'):return 'Validation evidence or review inventory'
 if p.startswith('docs/preproduction/reference-art/'):return 'Creative reference or provenance'
 if p.startswith('diorama/'):return 'Diorama production, export, validation or instructions'
 if p.startswith('previs/'):return 'Source-linked scene or review pipeline'
 if p.startswith('docs/preproduction/'):return 'Review index, coverage or gate status'
 return 'Project configuration'
out=R/'docs/preproduction/FILE_INDEX.md'
out.write_text('# Changed files and purpose\n\nComplete editable contents reside at the listed paths. Binary files are rendered assets or evidence.\n\n'+''.join(f'- `{p}` — {why(p)}.\n' for p in paths))
print('Indexed',len(paths),'changed files')
