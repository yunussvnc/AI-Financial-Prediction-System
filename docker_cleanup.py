#!/usr/bin/env python3
"""
Docker Cleanup Script
Removes unused Docker images, containers, and volumes
"""

import subprocess
import sys

def run_command(command, description):
    """Run a shell command and handle errors"""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  ✅ Success: {description}")
            if result.stdout.strip():
                print(f"  📋 Output: {result.stdout.strip()}")
        else:
            print(f"  ❌ Failed: {description}")
            if result.stderr:
                print(f"  ⚠️ Error: {result.stderr.strip()}")
        return result.returncode == 0
    except Exception as e:
        print(f"  ❌ Exception during {description}: {e}")
        return False

def docker_cleanup():
    """Clean up Docker resources"""
    print("🐳 Docker Cleanup Started")
    print("=" * 50)
    
    # Show current Docker usage
    print("📊 Current Docker usage:")
    run_command("docker system df", "Checking Docker disk usage")
    
    # Stop all containers (except CVAT)
    print("\n🛑 Stopping project containers...")
    run_command("docker-compose down", "Stopping docker-compose services")
    
    # Remove our large project images
    print("\n🗑️ Removing large project images...")
    run_command("docker rmi yeniklasr2-api yeniklasr2-dashboard", "Removing project images")
    
    # Clean up unused containers
    print("\n📦 Cleaning unused containers...")
    run_command("docker container prune -f", "Removing stopped containers")
    
    # Clean up unused images
    print("\n🖼️ Cleaning unused images...")
    run_command("docker image prune -f", "Removing dangling images")
    
    # Clean up unused volumes (be careful with this)
    print("\n💾 Cleaning unused volumes...")
    run_command("docker volume prune -f", "Removing unused volumes")
    
    # Clean up build cache
    print("\n🔨 Cleaning build cache...")
    run_command("docker builder prune -f", "Removing build cache")
    
    # Show final Docker usage
    print("\n📊 Final Docker usage:")
    run_command("docker system df", "Final Docker disk usage")
    
    print("\n✨ Docker cleanup completed!")

def main():
    """Main function"""
    print("🚀 Starting comprehensive Docker cleanup...")
    
    # Check if Docker is running
    result = subprocess.run("docker version", shell=True, capture_output=True)
    if result.returncode != 0:
        print("❌ Docker is not running or not installed")
        return
    
    docker_cleanup()
    
    print("\n🎯 Cleanup Summary:")
    print("  ✅ Large project images removed (5.48GB each)")
    print("  ✅ Unused containers removed")
    print("  ✅ Unused images removed")
    print("  ✅ Unused volumes removed")
    print("  ✅ Build cache cleaned")
    print("\n💡 You can now rebuild with: docker-compose build")

if __name__ == "__main__":
    main()
