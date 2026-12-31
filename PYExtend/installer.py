
import subprocess
import sys
from pathlib import Path

print("================================")
print("       PYEXTEND INSTALLER")
print("================================")

# Find the folder containing this installer
project_folder = Path(__file__).resolve().parent

# Find the package configuration
config_file = project_folder / "pyproject.toml"
package_folder = project_folder / "pyex"

if not config_file.is_file():
    print("ERROR: pyproject.toml was not found!")
    sys.exit(1)

if not package_folder.is_dir():
    print("ERROR: pyex package folder was not found!")
    sys.exit(1)

print(f"Found PyExtend at:\n{project_folder}")
print("\nInstalling PyExtend...")

try:
    subprocess.check_call([
        sys.executable,
        "-m",
        "pip",
        "install",
        str(project_folder)
    ])

    print("\n================================")
    print("   PYEXTEND INSTALLED!")
    print("================================")
    print("You can now use:")
    print("import pyex")

except subprocess.CalledProcessError:
    print("\nInstallation failed.")
    sys.exit(1)
