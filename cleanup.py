#!/usr/bin/env python3
"""
Codebase Cleanup Script
Removes temporary files, cache files, and unnecessary artifacts
"""

import os
import shutil
import glob
import sys
from pathlib import Path

def remove_pycache_dirs():
    """Remove all __pycache__ directories and .pyc files"""
    print("🧹 Cleaning Python cache files...")
    
    removed_count = 0
    
    # Remove __pycache__ directories
    for root, dirs, files in os.walk('.'):
        for dir_name in dirs[:]:  # Create a copy to modify during iteration
            if dir_name == '__pycache__':
                cache_path = os.path.join(root, dir_name)
                if 'venv' not in cache_path:  # Don't touch venv cache
                    try:
                        shutil.rmtree(cache_path)
                        print(f"  ✅ Removed: {cache_path}")
                        removed_count += 1
                        dirs.remove(dir_name)  # Don't recurse into removed directory
                    except Exception as e:
                        print(f"  ❌ Failed to remove {cache_path}: {e}")
    
    # Remove .pyc files
    for pyc_file in glob.glob('**/*.pyc', recursive=True):
        if 'venv' not in pyc_file:  # Don't touch venv files
            try:
                os.remove(pyc_file)
                print(f"  ✅ Removed: {pyc_file}")
                removed_count += 1
            except Exception as e:
                print(f"  ❌ Failed to remove {pyc_file}: {e}")
    
    print(f"🎯 Removed {removed_count} cache files/directories")

def clean_logs():
    """Clean old log files, keep only the latest"""
    print("\n📝 Cleaning log files...")
    
    logs_dir = Path('logs')
    if not logs_dir.exists():
        print("  ℹ️ No logs directory found")
        return
    
    log_files = list(logs_dir.glob('*.log'))
    
    # Keep only app.log and remove dated logs
    kept_logs = []
    removed_logs = []
    
    for log_file in log_files:
        if log_file.name == 'app.log':
            kept_logs.append(log_file.name)
        else:
            try:
                log_file.unlink()
                removed_logs.append(log_file.name)
                print(f"  ✅ Removed: {log_file}")
            except Exception as e:
                print(f"  ❌ Failed to remove {log_file}: {e}")
    
    print(f"  📊 Kept: {kept_logs}")
    print(f"  🗑️ Removed {len(removed_logs)} old log files")

def clean_temp_files():
    """Remove temporary files"""
    print("\n🗂️ Cleaning temporary files...")
    
    temp_patterns = [
        '**/*.tmp',
        '**/*.temp',
        '**/.DS_Store',
        '**/Thumbs.db',
        '**/desktop.ini',
        '**/*.swp',
        '**/*.swo',
        '**/*~'
    ]
    
    removed_count = 0
    
    for pattern in temp_patterns:
        for temp_file in glob.glob(pattern, recursive=True):
            if 'venv' not in temp_file:  # Don't touch venv files
                try:
                    os.remove(temp_file)
                    print(f"  ✅ Removed: {temp_file}")
                    removed_count += 1
                except Exception as e:
                    print(f"  ❌ Failed to remove {temp_file}: {e}")
    
    print(f"🎯 Removed {removed_count} temporary files")

def organize_requirements():
    """Organize requirements files"""
    print("\n📦 Organizing requirements files...")
    
    req_files = ['requirements.txt', 'requirements-light.txt']
    existing_files = [f for f in req_files if os.path.exists(f)]
    
    print(f"  📋 Found requirements files: {existing_files}")
    
    # Check if we need requirements-light.txt
    if os.path.exists('requirements-light.txt'):
        print("  ✅ requirements-light.txt exists (used for faster builds)")
    
    if os.path.exists('requirements.txt'):
        print("  ✅ requirements.txt exists (full dependencies)")

def clean_data_directories():
    """Clean empty data directories but preserve structure"""
    print("\n📁 Cleaning data directories...")
    
    data_dirs = ['data/models', 'data/processed', 'data/raw']
    
    for dir_path in data_dirs:
        if os.path.exists(dir_path):
            files_in_dir = os.listdir(dir_path)
            if not files_in_dir:
                print(f"  📂 {dir_path} is empty (ready for data)")
            else:
                print(f"  📂 {dir_path} contains {len(files_in_dir)} items")
        else:
            print(f"  ❌ {dir_path} does not exist")

def show_disk_usage():
    """Show disk usage of major directories"""
    print("\n💾 Disk usage analysis...")
    
    def get_dir_size(path):
        total = 0
        try:
            for dirpath, dirnames, filenames in os.walk(path):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    try:
                        total += os.path.getsize(filepath)
                    except (OSError, FileNotFoundError):
                        pass
        except (OSError, FileNotFoundError):
            pass
        return total
    
    directories = {
        'venv': 'venv',
        'src': 'src',
        'logs': 'logs',
        'data': 'data',
        'notebooks': 'notebooks'
    }
    
    for name, path in directories.items():
        if os.path.exists(path):
            size = get_dir_size(path)
            size_mb = size / (1024 * 1024)
            print(f"  📊 {name}: {size_mb:.1f} MB")

def create_gitignore():
    """Create or update .gitignore file"""
    print("\n📝 Updating .gitignore...")
    
    gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db
desktop.ini

# Logs
logs/*.log
!logs/app.log

# Data files
data/raw/*
data/processed/*
data/models/*
!data/raw/.gitkeep
!data/processed/.gitkeep
!data/models/.gitkeep

# Temporary files
*.tmp
*.temp
*.cache

# Docker
.dockerignore

# Jupyter
.ipynb_checkpoints/

# Environment variables
.env
.env.local
"""
    
    try:
        with open('.gitignore', 'w', encoding='utf-8') as f:
            f.write(gitignore_content)
        print("  ✅ .gitignore updated successfully")
    except Exception as e:
        print(f"  ❌ Failed to update .gitignore: {e}")

def main():
    """Main cleanup function"""
    print("🚀 Starting codebase cleanup...")
    print("=" * 50)
    
    # Show initial disk usage
    show_disk_usage()
    
    # Clean cache files
    remove_pycache_dirs()
    
    # Clean logs
    clean_logs()
    
    # Clean temporary files
    clean_temp_files()
    
    # Organize requirements
    organize_requirements()
    
    # Check data directories
    clean_data_directories()
    
    # Update gitignore
    create_gitignore()
    
    print("\n" + "=" * 50)
    print("✨ Cleanup completed!")
    
    # Show final disk usage
    show_disk_usage()
    
    print("\n📋 Summary:")
    print("  ✅ Python cache files removed")
    print("  ✅ Old log files cleaned")
    print("  ✅ Temporary files removed")
    print("  ✅ .gitignore updated")
    print("  ✅ Directory structure preserved")

if __name__ == "__main__":
    main()
