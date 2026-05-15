"""
Setup script for Airbnb Goa Scraper
Installs dependencies and configures Playwright
"""

import subprocess
import sys
from pathlib import Path


def run_command(command: list, description: str) -> bool:
    """Run a command and report results."""
    print(f"\n{'='*50}")
    print(f"▶ {description}")
    print(f"{'='*50}")
    try:
        result = subprocess.run(command, check=True, text=True)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed with error:")
        print(e)
        return False
    except FileNotFoundError:
        print(f"✗ Command not found. Please ensure it's installed and in PATH")
        return False


def main():
    """Main setup process."""
    print("\n" + "="*50)
    print("AIRBNB GOA SCRAPER - SETUP")
    print("="*50)
    
    project_root = Path(__file__).parent
    python_exe = sys.executable
    
    # Step 1: Upgrade pip
    print("\n[1/4] Upgrading pip...")
    run_command(
        [python_exe, "-m", "pip", "install", "--upgrade", "pip"],
        "Pip upgrade"
    )
    
    # Step 2: Install Python dependencies
    print("\n[2/4] Installing Python packages...")
    requirements_file = project_root / "requirements.txt"
    if requirements_file.exists():
        run_command(
            [python_exe, "-m", "pip", "install", "-r", str(requirements_file)],
            "Install requirements"
        )
    else:
        print(f"✗ requirements.txt not found at {requirements_file}")
        return False
    
    # Step 3: Install Playwright browsers
    print("\n[3/4] Installing Playwright browsers...")
    run_command(
        [python_exe, "-m", "playwright", "install"],
        "Playwright browser installation"
    )
    
    # Step 4: Create necessary directories
    print("\n[4/4] Creating project directories...")
    directories = [
        project_root / "data",
        project_root / "logs",
        project_root / "src" / "scraper",
        project_root / "src" / "database",
        project_root / "src" / "utils",
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"✓ Created/verified: {directory}")
    
    # Summary
    print("\n" + "="*50)
    print("SETUP COMPLETED SUCCESSFULLY!")
    print("="*50)
    print("\nNext steps:")
    print("1. Edit src/config.py to customize settings")
    print("2. Run: python main.py")
    print("\nFor help, see README.md")
    print("="*50 + "\n")


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ Setup failed with error: {e}")
        sys.exit(1)
