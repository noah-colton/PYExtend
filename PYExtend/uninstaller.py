
import subprocess
import sys

print("================================")
print("      PYEXTEND UNINSTALLER")
print("================================")

print("\nUninstalling PyExtend...")

try:
    subprocess.check_call([
        sys.executable,
        "-m",
        "pip",
        "uninstall",
        "-y",
        "pyextend-n14c"
    ])

    print("\n================================")
    print("   PYEXTEND UNINSTALLED!")
    print("================================")

except subprocess.CalledProcessError:
    print("\nUninstallation failed.")
    sys.exit(1)
