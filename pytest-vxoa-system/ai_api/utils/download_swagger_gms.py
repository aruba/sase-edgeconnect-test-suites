#!/usr/bin/env python3
"""
Download OpenAPI Specification from Orchestrator
=================================================

This script downloads the OpenAPI/Swagger specification from an Orchestrator
using the testbed configuration specified by PYUNIT_TESTBED environment variable.

Requirements:
    - PYUNIT_TESTBED environment variable must be set
    - Testbed must contain Orchestrator configuration
    - Orchestrator must be reachable and have valid credentials

Output:
    - Saves spec to: ai_api/api_specs/orchestrator_openapi_spec.json
    - Displays summary of endpoints and API version

Usage:
    $ export PYUNIT_TESTBED=autofeat1
    $ python ai_api/utils/download_swagger_gms.py
    
    Or use VSCode launch.json:
    {
        "name": "Download Orchestrator Swagger",
        "type": "debugpy",
        "request": "launch",
        "program": "${workspaceFolder}/ai_api/utils/download_swagger_gms.py",
        "console": "integratedTerminal",
        "cwd": "${workspaceFolder}",
        "python": "/home/jenkins/git/venv_pytest_python_3.8/bin/python",
        "env": {
            "PYUNIT_TESTBED": "autofeat1"
        }
    }

Author: SQA Automation Team
"""

import sys
import os
import logging

logger = logging.getLogger(__name__)

# Add required paths
script_dir = os.path.dirname(os.path.abspath(__file__))
ai_api_dir = os.path.dirname(script_dir)
pytest_system_dir = os.path.dirname(ai_api_dir)
sys.path.insert(0, pytest_system_dir)

# Standalone scripts need to find pytest-tools-lib from PYTHONPATH
# because they're executed directly (not via pytest which sets up paths)
# When run via pytest, PYTHONPATH is: export PYTHONPATH=$PYTHONPATH:$WORKSPACE/tools
toolspath = None
pythonpath = os.environ.get("PYTHONPATH", "")
for path in pythonpath.split(":"):
    if "/test_tools" in path or "/tools" in path or "/pytest-tools" in path:
        toolspath = path
        break

if toolspath is None:
    logger.error("toolspath is empty. please check the pythonpath")
    print("\n❌ ERROR: PYTHONPATH not set correctly!")
    print("Please set PYTHONPATH to include pytest-tools-lib:")
    print("  export PYTHONPATH=/home/jenkins/git/pytest-tools-lib:$PYTHONPATH")
    sys.exit(1)

sys.path.insert(0, toolspath)

from api.common.gmsrestsession import downloadSwaggerSpec
from api.common.globals import GmsTestGlobals
from Testbed import Testbed


def main():
    """Main function to download Orchestrator OpenAPI spec."""
    print("=" * 70)
    print("Orchestrator OpenAPI Specification Download")
    print("=" * 70)
    
    # Check environment variable
    testbed_name = os.environ.get('PYUNIT_TESTBED')
    if not testbed_name:
        print("\n❌ ERROR: PYUNIT_TESTBED environment variable not set!")
        print("\nUsage:")
        print("  $ export PYUNIT_TESTBED=autofeat1")
        print("  $ python ai_api/utils/download_swagger_gms.py")
        sys.exit(1)
    
    print(f"\nTestbed: {testbed_name}")
    
    try:
        # Load testbed
        testbed = Testbed(testbed_name)
        orchestrators = testbed.GMSs()
        
        if not orchestrators:
            print("\n❌ ERROR: No Orchestrator found in testbed!")
            print(f"   Testbed '{testbed_name}' has no GMS defined")
            sys.exit(1)
        
        # Use first orchestrator
        orchestrator = orchestrators[0]
        print(f"\nOrchestrator: {orchestrator.get('name', 'Unknown')}")
        print(f"  Address: {orchestrator.get('mgmt_addr', 'Unknown')}")
        print(f"  User:    {orchestrator.get('login', 'Unknown')}")
        
        # Set global for gmsrestsession
        GmsTestGlobals.GMSHOST = orchestrator
        
        # Create output directory
        output_dir = os.path.join(pytest_system_dir, "ai_api", "api_specs")
        os.makedirs(output_dir, exist_ok=True)
        output_file = os.path.join(output_dir, "gms_openapi_spec.json")
        
        print(f"\nDownloading OpenAPI spec from {orchestrator['mgmt_addr']}...")
        print("Using /apiDocs endpoint...")
        
        # Download spec
        spec = downloadSwaggerSpec(output_file)
        
        # Display results
        print("\n" + "=" * 70)
        if spec and not spec.get('error'):
            print("✅ SUCCESS! Orchestrator OpenAPI spec downloaded")
            print("=" * 70)
            
            # Display spec information
            paths = spec.get('paths', {})
            info = spec.get('info', {})
            servers = spec.get('servers', [{}])
            
            print(f"  API Title:    {info.get('title', 'N/A')}")
            print(f"  API Version:  {info.get('version', 'N/A')}")
            print(f"  Base URL:     {servers[0].get('url', 'N/A')}")
            print(f"  Endpoints:    {len(paths)}")
            print(f"  Output File:  {output_file}")
            
            # Show sample endpoints
            if paths:
                print("\n  Sample endpoints:")
                for i, path in enumerate(list(paths.keys())[:15]):
                    methods = list(paths[path].keys())
                    methods_str = ', '.join([m.upper() for m in methods if m != 'parameters'])
                    print(f"    {i+1:2d}. {methods_str:20s} {path}")
                
                if len(paths) > 15:
                    print(f"    ... and {len(paths) - 15} more endpoints")
            
            print("\n✅ Spec saved and ready for AI-assisted API generation! 🚀")
            print("=" * 70)
            
        else:
            print("❌ FAILED to download Orchestrator OpenAPI spec")
            print("=" * 70)
            if spec and spec.get('error'):
                print(f"  Error: {spec['error']}")
            print("\nTroubleshooting:")
            print("  - Check Orchestrator connectivity")
            print("  - Verify credentials in testbed")
            print("  - Check firewall rules")
            print("  - Ensure Orchestrator has apiDocs endpoint enabled")
            sys.exit(1)
    
    except Exception as e:
        print("\n❌ ERROR occurred:")
        print(f"   {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
