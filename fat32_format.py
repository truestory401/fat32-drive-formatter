import subprocess
import sys
import re

def run(cmd):
    print(" ".join(cmd))
    subprocess.run(cmd, check=True)

def is_removable(device):
    try:
        name = device.replace("/dev/", "")
        rm = subprocess.check_output(
            ["lsblk", "-no", "RM", f"/dev/{name}"]
        ).decode().strip()
        return rm == "1"
    except:
        return False

def format_fat32(device, label="FAT32"):
    if not re.match(r"^/dev/sd[a-z]$", device):
        print("ERROR: Use a base device like /dev/sdb (not a partition)")
        sys.exit(1)

    if not is_removable(device):
        print("ERROR: Device is not removable. Refusing.")
        sys.exit(1)

    print("⚠️ THIS WILL ERASE ALL DATA ⚠️")
    print(f"Target: {device}")
    confirm = input("Type YES to continue: ")

    if confirm != "YES":
        print("Aborted.")
        sys.exit(0)

    # Unmount anything mounted
    run(["sudo", "umount", f"{device}*"])

    # Wipe filesystem signatures
    run(["sudo", "wipefs", "-a", device])

    # Format FAT32
    run([
        "sudo", "mkfs.vfat",
        "-F", "32",
        "-n", label,
        device
    ])

    print(f"✅ {device} formatted as FAT32 with label '{label}'")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: sudo python3 fat32_format.py /dev/sdX [LABEL]")
        sys.exit(1)

    device = sys.argv[1]
    label = sys.argv[2] if len(sys.argv) > 2 else "FAT32"

    format_fat32(device, label)
