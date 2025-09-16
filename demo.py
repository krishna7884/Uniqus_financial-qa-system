#!/usr/bin/env python3
"""
Comprehensive Demo for Financial Q&A System
Demonstrates all system capabilities with realistic financial data
"""

import sys
import os
from clean_demo import run_comprehensive_demo, run_quick_demo

def main():
    """Main demo entry point"""
    if len(sys.argv) > 1 and sys.argv[1] == "--quick":
        run_quick_demo()
    else:
        run_comprehensive_demo()

if __name__ == "__main__":
    main()