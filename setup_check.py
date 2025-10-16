"""
Setup Verification Script for Error Boundaries

Run this script to verify your installation is ready to go.
"""

import sys
from pathlib import Path
import importlib.util

def check_python_version():
    """Check Python version."""
    version = sys.version_info
    if version.major == 3 and version.minor >= 10:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - Need Python 3.10+")
        return False

def check_package(package_name, import_name=None):
    """Check if a package is installed."""
    if import_name is None:
        import_name = package_name
    
    spec = importlib.util.find_spec(import_name)
    if spec is not None:
        print(f"✅ {package_name} - Installed")
        return True
    else:
        print(f"❌ {package_name} - Not installed (pip install {package_name})")
        return False

def check_directory(path, description):
    """Check if a directory exists."""
    if Path(path).exists():
        print(f"✅ {description} - Found")
        return True
    else:
        print(f"⚠️  {description} - Not found (will be created on first run)")
        return True  # Not critical, can be created

def check_file(path, description, required=True):
    """Check if a file exists."""
    if Path(path).exists():
        print(f"✅ {description} - Found")
        return True
    else:
        if required:
            print(f"❌ {description} - Not found")
        else:
            print(f"⚠️  {description} - Not found (optional)")
        return not required

def check_env_file():
    """Check .env configuration."""
    env_path = Path(".env")
    if env_path.exists():
        print(f"✅ .env file - Found")
        
        # Check for API keys
        with open(env_path, 'r') as f:
            content = f.read()
            
        has_anthropic = "ANTHROPIC_API_KEY" in content and "your_" not in content
        has_openai = "OPENAI_API_KEY" in content and "your_" not in content
        
        if has_anthropic or has_openai:
            print("✅ API key(s) configured")
            return True
        else:
            print("⚠️  No API keys found in .env (needed for AI bots)")
            print("   You can still play with: python main.py --no-bots")
            return True
    else:
        print(f"⚠️  .env file - Not found")
        print("   Copy .env.example to .env and add your API key")
        print("   Or run without bots: python main.py --no-bots")
        return True  # Not critical

def check_chromadb():
    """Check if ChromaDB knowledge base exists."""
    chroma_paths = [
        Path("data/knowledge/chroma_db"),
        Path("data/knowledge.chromadb"),
    ]
    
    for path in chroma_paths:
        if path.exists() and any(path.iterdir()):
            print(f"✅ Knowledge base - Found at {path}")
            return True
    
    print(f"⚠️  Knowledge base - Not found")
    print("   Will be generated on first run from JSON seed files")
    return True  # Not critical, can regenerate

def main():
    """Run all checks."""
    print("=" * 60)
    print("Error Boundaries - Setup Check")
    print("=" * 60)
    print()
    
    all_good = True
    
    # Check Python version
    print("📋 Checking Python version...")
    all_good = check_python_version() and all_good
    print()
    
    # Check required packages
    print("📦 Checking required packages...")
    packages = [
        ("pygame", "pygame"),
        ("chromadb", "chromadb"),
        ("networkx", "networkx"),
        ("numpy", "numpy"),
        ("python-dotenv", "dotenv"),
    ]
    
    for package_name, import_name in packages:
        all_good = check_package(package_name, import_name) and all_good
    print()
    
    # Check optional packages
    print("📦 Checking optional packages (for AI bots)...")
    optional_packages = [
        ("anthropic", "anthropic"),
        ("openai", "openai"),
        ("mcp", "mcp"),
        ("flask", "flask"),
        ("flask-cors", "flask_cors"),
    ]
    
    for package_name, import_name in optional_packages:
        check_package(package_name, import_name)
    print()
    
    # Check directories
    print("📁 Checking directories...")
    check_directory("assets/sprites", "Assets directory")
    check_directory("data", "Data directory")
    check_directory("engine", "Engine directory")
    check_directory("game", "Game directory")
    check_directory("bots", "Bots directory")
    print()
    
    # Check important files
    print("📄 Checking important files...")
    all_good = check_file("main.py", "Main entry point", required=True) and all_good
    all_good = check_file("config.py", "Configuration", required=True) and all_good
    check_file(".env.example", ".env example file", required=False)
    print()
    
    # Check configuration
    print("⚙️  Checking configuration...")
    check_env_file()
    check_chromadb()
    print()
    
    # Summary
    print("=" * 60)
    if all_good:
        print("✅ All critical checks passed!")
        print()
        print("You're ready to go! Try:")
        print("  python main.py --no-bots    # Play games without AI")
        print("  python main.py              # Full experience with AI bots")
    else:
        print("❌ Some critical checks failed")
        print()
        print("Please install missing packages:")
        print("  pip install pygame chromadb networkx numpy python-dotenv")
        print()
        print("For full AI features, also install:")
        print("  pip install anthropic openai mcp flask flask-cors")
    print("=" * 60)
    
    return 0 if all_good else 1

if __name__ == "__main__":
    sys.exit(main())

