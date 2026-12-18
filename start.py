"""Khởi chạy hoặc tự kiểm tra đồ án từ VS Code (Windows, Python 3.11/3.12)."""
import argparse
import hashlib
import os
import socket
from pathlib import Path
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent
ENV = ROOT / '.venv'
REQ = ROOT / 'requirements.txt'


def port_number(value):
    port = int(value)
    if not 1024 <= port <= 65535:
        raise argparse.ArgumentTypeError('Port must be between 1024 and 65535.')
    return port


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description='IT Career Analytics - Core Edition')
    parser.add_argument('--dark', action='store_true', help='Dark theme')
    parser.add_argument('--port', type=port_number, default=8501, help='Local server port')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--check', action='store_true', help='Check environment, model and sample data')
    modes.add_argument('--test', action='store_true', help='Run core automated tests')
    modes.add_argument('--test-ui', action='store_true', help='Run Streamlit AppTest smoke tests (not browser visual QA)')
    return parser.parse_args(argv)


def prepare_environment():
    if not (3, 11) <= sys.version_info[:2] < (3, 14):
        raise RuntimeError('Use Python 3.11, 3.12 or 3.13 (3.12 recommended). Check python --version.')
    python = ENV / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    if not python.is_file():
        print('Creating virtual environment...', flush=True)
        venv.EnvBuilder(with_pip=True).create(ENV)
    if subprocess.run([str(python), '--version'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        raise RuntimeError('The .venv is broken. Remove only .venv, then run python start.py again.')
    marker = ENV / 'requirements.sha256'
    checksum = hashlib.sha256(REQ.read_bytes()).hexdigest()
    check = [str(python), '-c', 'import streamlit,pandas,numpy,sklearn,plotly,joblib']
    installed = subprocess.run(check, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    if not installed or not marker.is_file() or marker.read_text().strip() != checksum:
        print('Installing required libraries (internet needed for first run)...', flush=True)
        subprocess.check_call([str(python), '-m', 'pip', 'install', '-r', str(REQ)])
        marker.write_text(checksum)
    return str(python)


def check_port(port):
    """Fail early with a clear message instead of opening the previous version."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        try:
            sock.bind(('127.0.0.1', port))
        except OSError as err:
            raise RuntimeError(f'Port {port} is busy. Stop the old app (Ctrl+C) or use python start.py --port 8502.') from err


def main(argv=None):
    args = parse_args(argv)
    os.chdir(ROOT)
    if not (args.check or args.test or args.test_ui):
        check_port(args.port)
    python = prepare_environment()
    if args.check:
        return subprocess.call([python, '-m', 'project_checks.check_project'])
    if args.test:
        return subprocess.call([python, '-m', 'unittest', 'discover', '-s', 'tests', '-v'])
    if args.test_ui:
        return subprocess.call([python, '-m', 'project_checks.check_ui'])
    print(f'Starting IT Career Analytics: http://localhost:{args.port}', flush=True)
    command = [python, '-m', 'streamlit', 'run', str(ROOT / 'app.py'), f'--server.port={args.port}']
    if args.dark:
        command += ['--theme.base=dark', '--theme.backgroundColor=#0F172A', '--theme.secondaryBackgroundColor=#1E293B', '--theme.textColor=#E2E8F0', '--theme.primaryColor=#60A5FA']
    return subprocess.call(command)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print('Stopped.')
    except (OSError, subprocess.CalledProcessError, RuntimeError) as err:
        print(f'Could not start: {err}\nCheck Python and internet connection. If .venv is damaged, remove only .venv and retry.')
        sys.exit(1)
