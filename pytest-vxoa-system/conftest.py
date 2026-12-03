"""
=============================================================================
PYTEST CONFIGURATION AND LOGGING ARCHITECTURE
=============================================================================

This conftest.py implements a comprehensive logging system that produces:
1. Terminal output: INFO/DEBUG logs + pytest FAILURES + Test Summary (no duplicates)
2. Text log file: Exact mirror of terminal output (TestResult/pytest_log.txt)
3. HTML report: Includes "Captured log call" only (no stdout/stderr duplicates)
4. XML reports:
   - Full XML with captured logs for detailed analysis
   - Zephyr XML without logs for test management upload

KEY COMPONENTS:
---------------
1. TeeStream: Writes output simultaneously to terminal and log file
2. pytest_configure: Sets up logging, creates TeeStream, configures pytest options
3. pytest_runtest_makereport: Filters HTML report sections (logs only, no stdout)
4. pytest_sessionfinish: Writes final summary, enhances XML with logs, creates Zephyr XML
   - Sanitizes XML to remove invalid characters (0x0-0x8, 0xB, 0xC, 0xE-0x1F, etc.)
   - Strips ANSI escape sequences from XML content
5. pytest_unconfigure: Cleans up and closes log file

CONFIGURATION NOTES:
--------------------
- warnings.filterwarnings: Suppresses PytestUnknownMarkWarning (duplicated in pytest.ini)
- showcapture='no': Prevents "Captured stdout call" from appearing on terminal
- log_cli_level=DEBUG: Shows DEBUG logs on terminal (also in pytest.ini)
- Invalid XML characters removed to prevent Jenkins parsing errors (Unicode 0x2, etc.)
- ANSI codes stripped from XML to prevent Jenkins parsing errors

INTERACTION WITH run_tests.py:
-------------------------------
- run_tests.py sets up EARLY logging before pytest starts (for initialization)
- conftest.py takes over logging once pytest.main() is called
- Both use TeeStream pattern to write to terminal + file simultaneously

XML SANITIZATION:
-----------------
The pytest_sessionfinish hook now sanitizes XML files in two stages:
1. Sanitizes the entire XML file created by pytest (removes invalid chars before parsing)
2. Sanitizes log content added to system-out elements (removes invalid chars from logs)

Valid XML 1.0 characters: #x9 | #xA | #xD | [#x20-#xD7FF] | [#xE000-#xFFFD]
Invalid characters are replaced with empty string to ensure Jenkins compatibility.
=============================================================================
"""

import pytest
import logging
import sys
import warnings
from _pytest.warning_types import PytestUnknownMarkWarning
from _pytest.terminal import TerminalReporter
from typing import List
import datetime
import time
import os
import re
from xml.etree import ElementTree as ET
from functools import wraps


# Suppress PytestUnknownMarkWarning globally (duplicated in pytest.ini for safety)
warnings.filterwarnings("ignore", category=PytestUnknownMarkWarning)


# ------------------ Assertion Functions ------------------

def assert_equal(a, b, msg=None):
    """Assert that two values are equal."""
    assert a == b, msg or f"Expected {a} to be equal to {b}"

def assert_not_equal(a, b, msg=None):
    """Assert that two values are not equal."""
    assert a != b, msg or f"Expected {a} to not be equal to {b}"

def assert_true(condition, msg=None):
    """Assert that a condition is True."""
    assert condition, msg or "Expected condition to be True"

def assert_false(condition, msg=None):
    """Assert that a condition is False."""
    assert not condition, msg or "Expected condition to be False"

def assert_raises(exception, func, *args, **kwargs):
    """Assert that a function raises a specific exception."""
    with pytest.raises(exception):
        func(*args, **kwargs)


# ------------------ Timeout Decorator ------------------

def time_out(time_limit):
    """Raises TimeoutError if the decorated method does not finish in time."""
    import signal

    def cb_timeout(signum, frame):
        raise TimeoutError("Time out after waiting " + str(time_limit) + " seconds.")

    def return_method(func):
        """Turns function into decorated function."""
        @wraps(func)
        def new_method(*kargs, **kwargs):
            previous_handler = signal.signal(signal.SIGALRM, cb_timeout)
            try:
                signal.alarm(time_limit)
                return func(*kargs, **kwargs)
            finally:
                signal.alarm(0)
                signal.signal(signal.SIGALRM, previous_handler)
        return new_method
    return return_method


# ------------------ Fixtures ------------------

@pytest.fixture(autouse=True)
def log_steps(request):
    def log(message):
        if hasattr(request.node, 'rep_call'):
            if not hasattr(request.node.rep_call, 'steps'):
                request.node.rep_call.steps = []
            request.node.rep_call.steps.append(message)
    return log


@pytest.fixture(scope="class", autouse=True)
def before_class(request):
    """Runs before any test in the class."""
    if hasattr(request.cls, "setUpclass"):
        request.cls.setUpclass()
    yield
    if hasattr(request.cls, "tearDownclass"):
        request.cls.tearDownclass()


@pytest.fixture(scope="class", autouse=True)
def after_class(request):
    """Runs after all tests in the class."""
    yield
    if hasattr(request.cls, "cleanup_class"):
        request.cls.cleanup_class()


def SkipTest(reason="Skipping this test"):
    """Skip a test with a reason."""
    pytest.skip(reason)


# ------------------ Global File Logger ------------------

_log_file = None
_original_stdout = None
_original_stderr = None


class TeeStream:
    """A stream that writes to multiple streams simultaneously."""
    def __init__(self, *streams):
        self.streams = streams

    def write(self, data):
        for stream in self.streams:
            try:
                stream.write(data)
                stream.flush()
            except Exception:
                pass

    def flush(self):
        for stream in self.streams:
            try:
                stream.flush()
            except Exception:
                pass

    def isatty(self):
        return any(hasattr(s, 'isatty') and s.isatty() for s in self.streams)


# ------------------ Pytest Hooks ------------------

def pytest_configure(config):
    """Configure pytest and setup file logging."""
    global _log_file, _original_stdout, _original_stderr

    # Save original streams
    _original_stdout = sys.stdout
    _original_stderr = sys.stderr

    # Create TestResult directory
    log_dir = os.path.join(os.getcwd(), "TestResult")
    os.makedirs(log_dir, exist_ok=True)
    log_file_path = os.path.join(log_dir, "pytest_log.txt")

    # Open log file
    _log_file = open(log_file_path, 'w')
    config._log_file = _log_file

    # Tee stdout and stderr to both terminal and file
    sys.stdout = TeeStream(_original_stdout, _log_file)
    sys.stderr = TeeStream(_original_stderr, _log_file)

    # Configure Python logging (for DEBUG/INFO messages from test code)
    # Only create terminal handler - file logging happens through Tee
    terminal_handler = logging.StreamHandler(_original_stdout)
    terminal_handler.setLevel(logging.DEBUG)
    terminal_handler.setFormatter(logging.Formatter('%(levelname)s:%(name)s:%(message)s'))

    logging.basicConfig(
        level=logging.DEBUG,
        format='%(levelname)s:%(name)s:%(message)s',
        handlers=[terminal_handler],
        force=True
    )

    # Disable pytest's captured output display on terminal to avoid duplicates
    config.option.showcapture = 'no'

    # Set log_cli_level to DEBUG to show DEBUG messages on terminal
    config.option.log_cli_level = 'DEBUG'

    # Initialize session start time
    terminal_reporter = config.pluginmanager.getplugin("terminalreporter")
    if terminal_reporter:
        terminal_reporter._sessionstarttime = time.time()


def pytest_unconfigure():
    """Cleanup and close log file."""
    global _log_file, _original_stdout, _original_stderr

    # Restore original streams
    if _original_stdout:
        sys.stdout = _original_stdout
    if _original_stderr:
        sys.stderr = _original_stderr

    if _log_file:
        _log_file.close()
        _log_file = None


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook to capture test reports and filter sections for HTML."""
    outcome = yield
    report = outcome.get_result()

    # Store longrepr for file logging
    if report.failed and call.when == "call":
        if hasattr(report, 'longrepr'):
            report._longreprtext = str(report.longrepr)
    
    # Filter sections for HTML report - remove stdout/stderr, keep only logs
    if hasattr(report, 'sections') and report.sections:
        filtered_sections = []
        for section_name, section_content in report.sections:
            # Keep only "Captured log" sections, skip stdout/stderr
            if 'log' in section_name.lower() and 'stdout' not in section_name.lower() and 'stderr' not in section_name.lower():
                filtered_sections.append((section_name, section_content))
        report.sections = filtered_sections


def pytest_sessionfinish(session):
    """Called after the whole test run finishes. Write final summary and process XML files."""
    global _log_file

    # Write final summary to file only
    if _log_file:
        terminal_reporter = session.config.pluginmanager.getplugin("terminalreporter")
        if terminal_reporter:
            passed = len(terminal_reporter.stats.get('passed', []))
            failed = len(terminal_reporter.stats.get('failed', []))
            skipped = len(terminal_reporter.stats.get('skipped', []))
            errors = len(terminal_reporter.stats.get('error', []))
            total = passed + failed + skipped

            session_start_time = getattr(terminal_reporter, '_sessionstarttime', time.time())
            session_duration = time.time() - session_start_time

            ver_info = get_app_version("TestResult/pytest_log.txt")
            _log_file.write(f"\n{ver_info},Tests:{total},Pass:{passed},Fail:{failed},Skipped:{skipped},Error:{errors}\n")
            _log_file.write(f"Duration: {session_duration:.2f}s\n")

    # XML processing for Zephyr and enhanced XML with logs
    if hasattr(session.config, 'option') and session.config.option.xmlpath:
        resultfile_path = session.config.option.xmlpath
        try:
            # Helper function to remove invalid XML characters
            def sanitize_xml_text(text):
                """Remove invalid XML characters and ANSI escape sequences from text.
                
                Valid XML characters according to XML 1.0 spec:
                #x9 | #xA | #xD | [#x20-#xD7FF] | [#xE000-#xFFFD] | [#x10000-#x10FFFF]
                """
                if not text:
                    return text
                
                # First remove ANSI escape sequences
                ansi_escape = re.compile(r'\x1b\[[0-9;]*m')
                text = ansi_escape.sub('', text)
                
                # Remove invalid XML characters
                # Valid: tab(0x9), newline(0xA), carriage return(0xD), and characters from 0x20 onwards
                # Invalid: 0x0-0x8, 0xB, 0xC, 0xE-0x1F, 0x7F-0x84, 0x86-0x9F
                invalid_xml_chars = re.compile(
                    u'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F-\x84\x86-\x9F'
                    u'\uFDD0-\uFDDF\uFFFE\uFFFF]'
                )
                return invalid_xml_chars.sub('', text)
            
            # Legacy function name for backward compatibility
            def strip_ansi(text):
                """Remove ANSI escape sequences from text (calls sanitize_xml_text for full cleanup)."""
                return sanitize_xml_text(text)

            # First, sanitize the XML file created by pytest (remove invalid chars)
            with open(resultfile_path, 'r', encoding='utf-8') as f:
                xml_content = f.read()
            
            # Sanitize the entire XML content
            xml_content = sanitize_xml_text(xml_content)
            
            with open(resultfile_path, 'w', encoding='utf-8') as f:
                f.write(xml_content)
            
            # Now, enhance the main XML file with captured log content
            tree = ET.parse(resultfile_path)
            root = tree.getroot()

            # Get terminal reporter to access test reports
            terminal_reporter = session.config.pluginmanager.getplugin("terminalreporter")

            for testsuite in root.findall('testsuite'):
                for testcase in testsuite.findall('testcase'):
                    # Find the corresponding report to get captured logs
                    if terminal_reporter:
                        test_nodeid = f"{testcase.get('classname', '')}.{testcase.get('name', '')}"

                        # Search through all test reports to find captured log content
                        for outcome in ['failed', 'passed', 'skipped']:
                            for report in terminal_reporter.stats.get(outcome, []):
                                if report.when == 'call' and hasattr(report, 'sections') and report.sections:
                                    # Extract captured log content
                                    log_content_parts = []
                                    for section_name, section_content in report.sections:
                                        if 'log' in section_name.lower() and 'stdout' not in section_name.lower():
                                            # Strip ANSI escape sequences before adding to XML
                                            clean_content = strip_ansi(section_content)
                                            log_content_parts.append(clean_content)

                                    if log_content_parts:
                                        # Add system-out element with captured log content (sanitized)
                                        log_text = '\n'.join(log_content_parts)
                                        system_out = ET.SubElement(testcase, 'system-out')
                                        system_out.text = sanitize_xml_text(log_text)
                                        break

            # Save the enhanced XML file (overwrite original)
            tree.write(resultfile_path, encoding='utf-8', xml_declaration=True)

            # Now create the Zephyr upload file (simplified version without logs)
            tree_zephyr = ET.parse(resultfile_path)
            root_zephyr = tree_zephyr.getroot()

            for testsuite in root_zephyr.findall('testsuite'):
                for testcase in testsuite.findall('testcase'):
                    # Remove system-out for zephyr file
                    for system_out in testcase.findall('system-out'):
                        testcase.remove(system_out)

                    # Simplify classname for zephyr
                    class_val = testcase.get('classname', None)
                    if not class_val:
                        testsuite.remove(testcase)
                        continue
                    else:
                        class_val_split = class_val.split('.')
                        testcase.set('classname', class_val_split[-1])

                    # Simplify test name for zephyr
                    test_name = testcase.get('name', None)
                    if test_name:
                        test_name_split = test_name.split('.')
                        testcase.set('name', test_name_split[-1])

            newresultfile_path = resultfile_path.replace(".xml", "_zephyr_upload.tmp")
            tree_zephyr.write(newresultfile_path)
        except Exception:
            pass


# ------------------ Terminal Reporter Customization ------------------

def get_session_start_time(self):
    """Get session start time from terminal reporter."""
    session_start = getattr(self, "_session_start", None)
    if session_start is not None:
        if hasattr(session_start, "time") and callable(session_start.time):
            return session_start.time()
        if isinstance(session_start, (float, int)):
            return float(session_start)
        try:
            return float(session_start)
        except Exception:
            pass
    session_start = getattr(self, "_sessionstarttime", None)
    if session_start is not None:
        if isinstance(session_start, (float, int)):
            return float(session_start)
        try:
            return float(session_start)
        except Exception:
            pass
    return time.time()


def format_session_duration(seconds: float) -> str:
    """Format the given seconds in a human readable manner."""
    if seconds < 60:
        return f"{seconds:.2f}s"
    else:
        dt = datetime.timedelta(seconds=int(seconds))
        return f"{seconds:.2f}s ({dt})"


def short_test_summary_edited(self) -> None:
    """Custom test summary on terminal without duplicates."""
    if not self.reportchars:
        return
    try:
        lines: List[str] = []
        seen = set()

        for item in self._session.items:
            nodeid = item.nodeid.split("::")[-1]
            for outcome in ["passed", "failed", "skipped", "error"]:
                for report in self.stats.get(outcome, []):
                    if report.nodeid == item.nodeid and report.nodeid not in seen:
                        seen.add(report.nodeid)
                        lines.append(f"{outcome.upper()} {nodeid}")
                        break

        if lines:
            self.write_sep("=", "Test Summary", cyan=True, bold=True)
            for line in lines:
                self.write_line(line)
    except Exception as e:
        print(f"Error in short_test_summary_edited: {e}")


def get_app_version(filename):
    """Extract GMS and appliance version from log file."""
    try:
        if not os.path.exists(filename):
            return ''
        with open(filename, "r") as logfile:
            log_lines = logfile.readlines()
            gms_ver = None
            app_ver = None
            for line in log_lines:
                if gms_ver is None:
                    gms_result = re.search(r'GMS version is: ([0-9._]+)', line)
                    if gms_result:
                        gms_ver = gms_result.group(1)
                if app_ver is None:
                    app_result = re.search(r'Appliance version is: ([0-9._]+)', line)
                    if app_result:
                        app_ver = app_result.group(1)
                if gms_ver and app_ver:
                    break

            version_info = ''
            if gms_ver:
                version_info = 'GMS ' + gms_ver
            if app_ver:
                if version_info == '':
                    version_info = 'VXOA ' + app_ver
                else:
                    version_info = version_info + ' VXOA ' + app_ver
            return version_info
    except Exception:
        return ''


def summary_stats_edited(self) -> None:
    """Custom summary stats with version info on terminal."""
    if self.verbosity < -1:
        return

    session_start_time = get_session_start_time(self)
    session_duration = time.time() - session_start_time

    (parts, main_color) = self.build_summary_stats_line()
    line_parts = []

    display_sep = self.verbosity >= 0
    if display_sep:
        fullwidth = self._tw.fullwidth
    for text, markup in parts:
        with_markup = self._tw.markup(text, **markup)
        if display_sep:
            fullwidth += len(with_markup) - len(text)
        line_parts.append(with_markup)
    msg = ", ".join(line_parts)

    main_markup = {main_color: True}
    duration = f" in {format_session_duration(session_duration)}"
    duration_with_markup = self._tw.markup(duration, **main_markup)
    if display_sep:
        fullwidth += len(duration_with_markup) - len(duration)
    msg += duration_with_markup

    if display_sep:
        markup_for_end_sep = self._tw.markup("", **main_markup)
        if markup_for_end_sep.endswith("\x1b[0m"):
            markup_for_end_sep = markup_for_end_sep[:-4]
        fullwidth += len(markup_for_end_sep)
        msg += markup_for_end_sep

    passed = len(self.stats.get('passed', []))
    failed = len(self.stats.get('failed', []))
    skipped = len(self.stats.get('skipped', []))
    errors = len(self.stats.get('error', []))
    total = passed + failed + skipped

    ver_info = get_app_version("TestResult/pytest_log.txt")
    if display_sep:
        self.write_sep("=", msg, fullwidth=fullwidth, **main_markup)
        self.write_line(f"{ver_info},Tests:{total},Pass:{passed},Fail:{failed},Skipped:{skipped},Error:{errors}")
    else:
        self.write_line(msg, **main_markup)


# Apply customizations to TerminalReporter
TerminalReporter.short_test_summary = short_test_summary_edited
TerminalReporter.summary_stats = summary_stats_edited


