#!/usr/bin/env python3
"""
AML System Launcher
Choose which version of the AML system to run
"""

import streamlit.web.cli as stcli
import sys
import os
import subprocess

def main():
    print("🕵️ AML Financial Intelligence System Launcher")
    print("=" * 50)
    print("Choose which system to run:")
    print("1. Enhanced AML System (Recommended)")
    print("2. Original AML System")
    print("3. Install Dependencies")
    print("4. Exit")
    
    while True:
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == "1":
            print("\n🚀 Starting Enhanced AML System...")
            print("The system will open in your default web browser.")
            print("Press Ctrl+C to stop the system.")
            try:
                subprocess.run([sys.executable, "-m", "streamlit", "run", "enhanced_aml_system.py"])
            except KeyboardInterrupt:
                print("\n🛑 Enhanced AML System stopped.")
            break
            
        elif choice == "2":
            print("\n🚀 Starting Original AML System...")
            print("The system will open in your default web browser.")
            print("Press Ctrl+C to stop the system.")
            try:
                subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
            except KeyboardInterrupt:
                print("\n🛑 Original AML System stopped.")
            break
            
        elif choice == "3":
            print("\n📦 Installing Dependencies...")
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
                print("✅ Dependencies installed successfully!")
            except Exception as e:
                print(f"❌ Error installing dependencies: {e}")
            break
            
        elif choice == "4":
            print("\n👋 Goodbye!")
            break
            
        else:
            print("❌ Invalid choice. Please enter 1, 2, 3, or 4.")

if __name__ == "__main__":
    main()
