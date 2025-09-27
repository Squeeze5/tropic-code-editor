"""
Terminal runner for Tropic Code Editor
Handles interactive Python programs with proper input/output
"""

import sys
import subprocess
import os

def run_python_interactive(filepath):
    """Run a Python file interactively in the current console"""
    # Run Python with unbuffered output for real-time display
    env = os.environ.copy()
    env['PYTHONUNBUFFERED'] = '1'
    env['PYTHONIOENCODING'] = 'utf-8'
    
    # Use sys.executable to run with the same Python interpreter
    proc = subprocess.Popen(
        [sys.executable, '-u', filepath],  # -u for unbuffered
        env=env,
        text=True,
        encoding='utf-8',
        errors='replace'
    )
    
    # Wait for completion
    return proc.wait()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        filepath = sys.argv[1]
        exit_code = run_python_interactive(filepath)
        sys.exit(exit_code)
    else:
        print("Usage: python terminal_runner.py <script.py>")