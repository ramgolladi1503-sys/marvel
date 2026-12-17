"""Reuse the Compound architecture with the proposal scene's camera."""
from pathlib import Path
shared = Path(__file__).resolve().parents[1] / 'compound-w22-3/build.py'
exec(compile(shared.read_text(), str(shared), 'exec'), {'__file__': __file__, '__name__': '__main__'})
