import os
import subprocess
import sys
import shutil

def run_command(command):
    """Run a shell command and print output."""
    print(f"Running: {command}")
    try:
        subprocess.check_call(command, shell=True)
        print("Command successful.")
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {e}")
        sys.exit(1)

def main():
    print("Initializing Crypto M&A Comparable Analyzer Project...")
    
    # Check for uv
    uv_available = shutil.which("uv") is not None
    
    if uv_available:
        print("uv detected. Using uv for fast environment setup.")
        run_command("uv venv")
        run_command("uv pip install -r requirements.txt")
    else:
        print("uv not found. Falling back to standard python venv.")
        run_command(f"{sys.executable} -m venv .venv")
        
        # Determine activation script based on OS (Linux assumed based on user context)
        pip_cmd = ".venv/bin/pip"
        if os.name == 'nt':
            pip_cmd = ".venv\\Scripts\\pip"
            
        run_command(f"{pip_cmd} install -r requirements.txt")

    print("\nSetup complete!")
    print("\nSetup complete! Launching application...")
    
    # Determine the python interpreter in the venv
    if os.name == 'nt':
        venv_python = os.path.join(".venv", "Scripts", "python")
    else:
        venv_python = os.path.join(".venv", "bin", "python")
    
    # Streamlit is installed as a module, so we can run it via python -m streamlit
    launch_cmd = f"{venv_python} -m streamlit run app.py"
    
    # If using uv, we can also use 'uv run' but direct venv python is reliable standard
    try:
        if uv_available:
            # If UV is used, 'uv run streamlit run app.py' is also an option, but let's stick to venv python for consistency
             run_command(launch_cmd)
        else:
             run_command(launch_cmd)
    except KeyboardInterrupt:
        print("\nApplication stopped.")

if __name__ == "__main__":
    main()
