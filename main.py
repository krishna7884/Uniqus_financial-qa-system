#!/usr/bin/env python3
"""
Main Entry Point for Financial Q&A System
Provides backward compatibility and easy access to the system
"""

import sys
import os
from financial_qa_system import main as system_main

if __name__ == "__main__":
    # Add current directory to Python path for imports
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    
    # Run the main system
    exit_code = system_main()
    sys.exit(exit_code)