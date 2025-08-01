#!/usr/bin/env python3
"""
Test Runner for KP RAG Dashboard Backend
Runs all tests and provides comprehensive reporting
"""

import sys
import os
import subprocess
import time
from pathlib import Path
from typing import List, Dict, Any
import json

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

def run_command(cmd: List[str], cwd: str = None) -> Dict[str, Any]:
    """
    Run a command and return the result
    """
    start_time = time.time()
    
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd or backend_dir,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        duration = time.time() - start_time
        
        return {
            'success': result.returncode == 0,
            'stdout': result.stdout,
            'stderr': result.stderr,
            'returncode': result.returncode,
            'duration': duration,
            'command': ' '.join(cmd)
        }
        
    except subprocess.TimeoutExpired:
        return {
            'success': False,
            'stdout': '',
            'stderr': 'Command timed out after 5 minutes',
            'returncode': -1,
            'duration': 300,
            'command': ' '.join(cmd)
        }
    except Exception as e:
        return {
            'success': False,
            'stdout': '',
            'stderr': str(e),
            'returncode': -1,
            'duration': time.time() - start_time,
            'command': ' '.join(cmd)
        }


def check_dependencies() -> Dict[str, Any]:
    """
    Check if all required dependencies are installed
    """
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'pytest',
        'pytest-asyncio',
        'fastapi',
        'sqlalchemy',
        'pandas',
        'openai',
        'pinecone-client'
    ]
    
    missing_packages = []
    installed_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            installed_packages.append(package)
        except ImportError:
            missing_packages.append(package)
    
    return {
        'success': len(missing_packages) == 0,
        'installed': installed_packages,
        'missing': missing_packages
    }


def run_unit_tests() -> Dict[str, Any]:
    """
    Run unit tests using pytest
    """
    print("🧪 Running unit tests...")
    
    cmd = [
        'python', '-m', 'pytest',
        'tests/',
        '-v',
        '--tb=short',
        '--cov=app',
        '--cov-report=term-missing',
        '--cov-report=html:htmlcov',
        '--cov-report=json:coverage.json'
    ]
    
    return run_command(cmd)


def run_integration_tests() -> Dict[str, Any]:
    """
    Run integration tests
    """
    print("🔗 Running integration tests...")
    
    cmd = [
        'python', '-m', 'pytest',
        'tests/test_rag_pipeline.py::TestRAGPipelineIntegration',
        '-v',
        '--tb=short'
    ]
    
    return run_command(cmd)


def run_api_tests() -> Dict[str, Any]:
    """
    Run API endpoint tests
    """
    print("🌐 Running API tests...")
    
    # Check if there are API test files
    api_test_files = list(Path('tests').glob('test_api_*.py'))
    
    if not api_test_files:
        return {
            'success': True,
            'stdout': 'No API test files found',
            'stderr': '',
            'returncode': 0,
            'duration': 0,
            'command': 'API tests'
        }
    
    cmd = [
        'python', '-m', 'pytest',
        'tests/test_api_*.py',
        '-v',
        '--tb=short'
    ]
    
    return run_command(cmd)


def run_linting() -> Dict[str, Any]:
    """
    Run code linting with flake8
    """
    print("🔍 Running code linting...")
    
    cmd = [
        'python', '-m', 'flake8',
        'app/',
        '--max-line-length=100',
        '--ignore=E501,W503'
    ]
    
    return run_command(cmd)


def run_type_checking() -> Dict[str, Any]:
    """
    Run type checking with mypy
    """
    print("🔍 Running type checking...")
    
    cmd = [
        'python', '-m', 'mypy',
        'app/',
        '--ignore-missing-imports',
        '--no-strict-optional'
    ]
    
    return run_command(cmd)


def generate_test_report(results: Dict[str, Any]) -> str:
    """
    Generate a comprehensive test report
    """
    report = []
    report.append("# 🧪 KP RAG Dashboard Test Report")
    report.append("")
    report.append(f"**Generated:** {time.strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("")
    
    # Summary
    total_tests = len(results)
    passed_tests = sum(1 for result in results.values() if result.get('success', False))
    failed_tests = total_tests - passed_tests
    
    report.append("## 📊 Summary")
    report.append("")
    report.append(f"- **Total Tests:** {total_tests}")
    report.append(f"- **Passed:** {passed_tests}")
    report.append(f"- **Failed:** {failed_tests}")
    report.append(f"- **Success Rate:** {(passed_tests/total_tests*100):.1f}%")
    report.append("")
    
    # Detailed Results
    report.append("## 📋 Detailed Results")
    report.append("")
    
    for test_name, result in results.items():
        status = "✅ PASS" if result.get('success', False) else "❌ FAIL"
        duration = f"{result.get('duration', 0):.2f}s"
        
        report.append(f"### {test_name}")
        report.append(f"**Status:** {status}")
        report.append(f"**Duration:** {duration}")
        report.append("")
        
        if result.get('stdout'):
            report.append("**Output:**")
            report.append("```")
            report.append(result['stdout'][:500] + "..." if len(result['stdout']) > 500 else result['stdout'])
            report.append("```")
            report.append("")
        
        if result.get('stderr') and not result.get('success', False):
            report.append("**Errors:**")
            report.append("```")
            report.append(result['stderr'][:500] + "..." if len(result['stderr']) > 500 else result['stderr'])
            report.append("```")
            report.append("")
    
    return "\n".join(report)


def main():
    """
    Main test runner function
    """
    print("🚀 Starting KP RAG Dashboard Test Suite")
    print("=" * 50)
    
    # Check dependencies first
    deps_result = check_dependencies()
    if not deps_result['success']:
        print("❌ Missing dependencies:")
        for pkg in deps_result['missing']:
            print(f"  - {pkg}")
        print("\nInstall missing packages with:")
        print(f"pip install {' '.join(deps_result['missing'])}")
        sys.exit(1)
    
    print("✅ All dependencies are installed")
    print()
    
    # Run all tests
    test_results = {}
    
    # Unit tests
    test_results['Unit Tests'] = run_unit_tests()
    
    # Integration tests
    test_results['Integration Tests'] = run_integration_tests()
    
    # API tests
    test_results['API Tests'] = run_api_tests()
    
    # Code quality checks
    test_results['Code Linting'] = run_linting()
    test_results['Type Checking'] = run_type_checking()
    
    # Generate and save report
    report = generate_test_report(test_results)
    
    # Save report to file
    report_file = backend_dir / 'test_report.md'
    with open(report_file, 'w') as f:
        f.write(report)
    
    # Print summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary")
    print("=" * 50)
    
    total_tests = len(test_results)
    passed_tests = sum(1 for result in test_results.values() if result.get('success', False))
    failed_tests = total_tests - passed_tests
    
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {failed_tests}")
    print(f"Success Rate: {(passed_tests/total_tests*100):.1f}%")
    print()
    
    # Print individual results
    for test_name, result in test_results.items():
        status = "✅ PASS" if result.get('success', False) else "❌ FAIL"
        duration = f"{result.get('duration', 0):.2f}s"
        print(f"{test_name:<20} {status} ({duration})")
    
    print()
    print(f"📄 Detailed report saved to: {report_file}")
    
    # Exit with appropriate code
    if failed_tests > 0:
        print("❌ Some tests failed!")
        sys.exit(1)
    else:
        print("✅ All tests passed!")
        sys.exit(0)


if __name__ == "__main__":
    main() 