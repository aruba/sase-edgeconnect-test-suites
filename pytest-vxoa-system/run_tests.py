import pytest
import testsuites
import re,os
import logging
from initialize import Initialization
import datetime
import shutil
import argparse
import sys

# Get the current date and time in the format YYYYMMDDHHMMSS
current_time = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s-%(message)s', datefmt='%H:%M:%S %m-%d')
modules = []
os.environ["TERM"] = "dumb"

# Setup early logging to TestResult directory
_ansi_escape_pattern = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
_early_log_file = None
_original_stdout = None
_original_stderr = None

class EarlyTeeWriter:
    """Tee writer for capturing output before pytest starts."""
    def __init__(self, original_stream, log_file):
        self.original_stream = original_stream
        self.log_file = log_file

    def write(self, text):
        if hasattr(self.original_stream, 'write'):
            self.original_stream.write(text)
        if self.log_file and text:
            try:
                clean_text = _ansi_escape_pattern.sub('', text)
                self.log_file.write(clean_text)
                self.log_file.flush()
            except Exception:
                pass

    def flush(self):
        if hasattr(self.original_stream, 'flush'):
            self.original_stream.flush()
        if self.log_file:
            try:
                self.log_file.flush()
            except Exception:
                pass

    def __getattr__(self, name):
        return getattr(self.original_stream, name)

# Setup early logging
log_dir = os.path.join(os.getcwd(), "TestResult")
os.makedirs(log_dir, exist_ok=True)
_early_log_file = open(os.path.join(log_dir, "pytest_log.txt"), 'w', encoding='utf-8')
_original_stdout = sys.stdout
_original_stderr = sys.stderr
sys.stdout = EarlyTeeWriter(_original_stdout, _early_log_file)
sys.stderr = EarlyTeeWriter(_original_stderr, _early_log_file)

def getAllModules(module):
    dirModule = os.listdir(module)
    dirModule.sort()
    regedModules = []
    moduleReg = re.compile("^__.*")
    pyReg = re.compile(".*py$")
    for m in dirModule:
        if re.match(moduleReg, m):
            continue
        elif m == ".svn":
            continue
        elif re.match(pyReg, m):
            regedModules.append(module+'/'+m.replace('.py', ''))
        elif os.path.isdir(module+'/'+m):
            regedModules.extend(getAllModules(module+'/'+m))
        else:
            continue
    return regedModules

# modules = getAllModules("testsuites")
# for module in modules:
#     module = module.replace('/','.')
#     try:
#         exec ("import " + module)
#     except Exception as e:
#         print(e)
#         #logging.warning("\033[1;35;40m%s: %s\033[0m" % (module, e.message))
#         logging.warning("\033[1;35;40m{}: {}\033[0m".format(module, e))
#     # finally:
#     #     pass

def parse_arguments():
    parser = argparse.ArgumentParser(
        description='Search for files containing a specific string and return their folder names.',
        allow_abbrev=False  # Prevents abbreviation of arguments
    )
    parser.add_argument('-m', type=str, help='list of testcases or testsuite -m option')
    parser.add_argument('-k', type=str, help='list of testcases or testsuite -k option')
    parser.add_argument('-x', action="store_true", help='exit on first failure -x option')
    args, remainder = parser.parse_known_args()  # Capture unknown arguments
    args.remainder = remainder  # Attach unknown arguments to args
    return args


def search_files(search_strings, root_dir='testsuites'):
    matching_folders = set()
    search_patterns = [re.escape(s.strip()) for s in search_strings.split(" or ")]
    print(search_patterns)
    test_files = set()
    SKIP_DIRS = {"venv", "__pycache__", ".git", "appliancemanager", "common"}
    for dirpath, dirnames, filenames in os.walk(root_dir):
        # Skip unnecessary directories
        parts = os.path.relpath(dirpath, root_dir).split(os.sep)
        if parts[0] in SKIP_DIRS:
            continue

        # Modify dirnames in-place to skip subdirectories
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]

        for f in filenames:
            if f.startswith("test_") or f.endswith(".py"):
                full_path = os.path.abspath(os.path.join(dirpath, f))
                for search_string in search_patterns:
                    try:
                        pattern = rf"\bpytest\.mark\.{search_string}\b"
                        with open(full_path, encoding='utf-8') as file:
                            file_content = file.read()
                            # Match patterns specifically within pytestmark list
                            if re.search(pattern, file_content):
                                test_files.add(full_path)
                    except Exception as e:
                        print(f"Error reading file {full_path}: {e}")
                        continue

    return sorted(test_files)

def search_folders(search_strings, root_dir='testsuites'):
    matching_folders = set()
    search_patterns = [re.escape(s.strip()) for s in search_strings.split(" or ")]
    print(search_patterns)
    for dirpath, _, filenames in os.walk(root_dir):
        for filename in filenames:
            if not filename.endswith('.py'):  # Only process .py files
                continue
            file_path = os.path.join(dirpath, filename)
            for search_string in search_patterns:
                try:
                    pattern = rf"\bpytest\.mark\.{search_string}\b"
                    with open(file_path, encoding='utf-8') as file:
                        file_content = file.read()
                        # Match patterns specifically within pytestmark list
                        if re.search(pattern, file_content):
                            abs_dirpath = os.path.abspath(dirpath)
                            matching_folders.add(abs_dirpath)
                            break
                except Exception as e:
                    print(f"Error reading file {file_path}: {e}")
                    continue

    # Filter matching folders based on the max depth condition
    filtered_folders = set()
    for folder in matching_folders:
        if re.match(r".*/testsuites/.*", folder):
            base_match = re.match(r"(.*?/testsuites)", folder)
            if base_match:
                base_path = base_match.group(1)
                relative_path = os.path.relpath(folder, base_path)
                depth = len(relative_path.split(os.sep))
                if depth <= 3:  # Max depth of 3
                    filtered_folders.add(folder)
                else:
                    # Add folder name up to depth 3
                    parts = folder.split(os.sep)
                    filtered_folders.add(os.sep.join(parts[:parts.index('testsuites') + 4]))
        else:
            filtered_folders.add(folder)

    if not filtered_folders:
        print("No matches found.")
    else:
        print(f"Matching folders: {filtered_folders}")
    return filtered_folders

def get_folder(group_name):
    if not group_name:
        print("Please provide a search string with -m or -k option.")
        return
    matching_folders = search_folders(group_name)
    for folder in matching_folders:
        print(folder)
    return matching_folders

if __name__ == '__main__':
    os.system("rm -rf TestResult/")
    args = parse_arguments()
    testpath = args.k           #Assume -k is used for direct test path (e.g., test_file.py::Class::method)
    group = args.m
    if group:
        group_name=' or '.join(group.split(','))
        x = list(get_folder(group_name))
        testsuite_path = " ".join(x)
        print(f"Test suite directory: {testsuite_path}")
        # test_files = search_files(group_name)
        # print(f"List of Test Files:{test_files}")
    # Base pytest arguments
    if testpath:
        print(f"Test case path: {testpath}")
        pytest_args = [
            testpath,
            '--keep-duplicates',
            '--tb=short',
            f'--junitxml=TestResult/{current_time}.xml',
            f'--html=TestResult/{current_time}.html',
            '--self-contained-html',
            '--disable-warnings',
        ]
    else:
        pytest_args = [
            *testsuite_path.split(),
            f'-m',
            f'{group_name}',
            f'--keep-duplicates',
            '--tb=short',
            f'--junitxml=TestResult/{current_time}.xml',
            f'--html=TestResult/{current_time}.html',
            '--self-contained-html',
            '--disable-warnings',
        ]
    # Add additional arguments from the command line
    print(pytest_args)
    pytest_args.extend(args.remainder)
    #
    if Initialization().initialize():
        if args.x:
            exit_code=pytest.main(['-x'] + pytest_args)
        else:
            exit_code=pytest.main(pytest_args)

        # Force flush of all output before cleanup
        sys.stdout.flush()
        sys.stderr.flush()
        if _early_log_file:
            try:
                _early_log_file.flush()
            except Exception:
                pass

        # Small delay to ensure all pytest hooks complete
        import time
        time.sleep(0.5)

        # Final flush
        sys.stdout.flush()
        sys.stderr.flush()
        if _early_log_file:
            try:
                _early_log_file.flush()
            except Exception:
                pass

        # Cleanup: restore stdout/stderr and close log file
        if _original_stdout:
            sys.stdout = _original_stdout
        if _original_stderr:
            sys.stderr = _original_stderr
        if _early_log_file:
            try:
                _early_log_file.close()
            except Exception:
                pass

        sys.exit(exit_code)