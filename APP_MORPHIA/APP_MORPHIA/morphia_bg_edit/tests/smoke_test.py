"""Run with: python -m compileall . ; DB smoke test is performed by main.py."""
import compileall
assert compileall.compile_dir('.', quiet=1)
print('Python syntax check passed.')
