"""
This plugin captures logging statements issued during test execution. When an
error or failure occurs, the captured log messages are attached to the running
test in the test.capturedLogging attribute, and displayed with the error failure
output. It is enabled by default but can be turned off with the option
``--nologcapture``.

You can filter captured logging statements with the ``--logging-filter`` option.
If set, it specifies which logger(s) will be captured; loggers that do not match
will be passed. Example: specifying ``--logging-filter=sqlalchemy,myapp``
will ensure that only statements logged via sqlalchemy.engine, myapp
or myapp.foo.bar logger will be logged.

You can remove other installed logging handlers with the
``--logging-clear-handlers`` option.
"""

import logging
import time
from logging.handlers import BufferingHandler
import threading

import traceback
import re
from time import localtime, strftime
import datetime
import os
from nose.plugins.xunit import author

from nose.plugins.base import Plugin
from nose.util import anyp, ln, safe_str
from nose.pyversion import force_unicode, format_exception
from nose.config import Config
from nose.result import TextTestResult
from nose.core import TextTestRunner

try:
    from io import StringIO
except ImportError:
    from io import StringIO
from collections import OrderedDict
log = logging.getLogger(__name__)


class FilterSet(object):
    def __init__(self, filter_components):
        self.inclusive, self.exclusive = self._partition(filter_components)

    # @staticmethod
    def _partition(components):
        inclusive, exclusive = [], []
        for component in components:
            if component.startswith('-'):
                exclusive.append(component[1:])
            else:
                inclusive.append(component)
        return inclusive, exclusive
    _partition = staticmethod(_partition)

    def allow(self, record):
        """returns whether this record should be printed"""
        if not self:
            # nothing to filter
            return True
        return self._allow(record) and not self._deny(record)

    # @staticmethod
    def _any_match(matchers, record):
        """return the bool of whether `record` starts with
        any item in `matchers`"""
        def record_matches_key(key):
            return record == key or record.startswith(key + '.')
        return anyp(bool, list(map(record_matches_key, matchers)))
    _any_match = staticmethod(_any_match)

    def _allow(self, record):
        if not self.inclusive:
            return True
        return self._any_match(self.inclusive, record)

    def _deny(self, record):
        if not self.exclusive:
            return False
        return self._any_match(self.exclusive, record)


class MyMemoryHandler(BufferingHandler):
    def __init__(self, capacity, logformat, logdatefmt, filters):
        BufferingHandler.__init__(self, capacity)
        fmt = logging.Formatter(logformat, logdatefmt)
        self.setFormatter(fmt)
        self.filterset = FilterSet(filters)
    def flush(self):
        pass # do nothing
    def truncate(self):
        self.buffer = []
    def filter(self, record):
        return self.filterset.allow(record.name)
    def __getstate__(self):
        state = self.__dict__.copy()
        del state['lock']
        return state
    def __setstate__(self, state):
        self.__dict__.update(state)
        self.lock = threading.RLock()


class LogCapture(Plugin):
    """
    Log capture plugin. Enabled by default. Disable with --nologcapture.
    This plugin captures logging statements issued during test execution,
    appending any output captured to the error or failure output,
    should the test fail or raise an error.
    """
    enabled = True
    env_opt = 'NOSE_NOLOGCAPTURE'
    name = 'logcapture'
    score = 500
    logformat = '%(asctime)s %(levelname)s-%(message)s'
    logdatefmt = None
    clear = False
    filters = ['-nose']

    def __init__(self):
        Plugin.__init__(self)
        self.test_summary = ''
        self.testIdDic = None
        self.success_count = 0
        self.case_result = ''
        self.error_details = ''
        self.case_author = ''
        self.retry_failed = False
        self.failure_seen = False
        self.retry_tests = []
        self.running_failed = False
        self.retry_result = OrderedDict()
        self.retry_success = 0


    def options(self, parser, env):
        """Register commandline options.
        """
        parser.add_option(
            "--nologcapture", action="store_false",
            default=not env.get(self.env_opt), dest="logcapture",
            help="Disable logging capture plugin. "
                 "Logging configurtion will be left intact."
                 " [NOSE_NOLOGCAPTURE]")
        parser.add_option(
            "--logging-format", action="store", dest="logcapture_format",
            default=env.get('NOSE_LOGFORMAT') or self.logformat,
            metavar="FORMAT",
            help="Specify custom format to print statements. "
                 "Uses the same format as used by standard logging handlers."
                 " [NOSE_LOGFORMAT]")
        parser.add_option(
            "--logging-datefmt", action="store", dest="logcapture_datefmt",
            default=env.get('NOSE_LOGDATEFMT') or self.logdatefmt,
            metavar="FORMAT",
            help="Specify custom date/time format to print statements. "
                 "Uses the same format as used by standard logging handlers."
                 " [NOSE_LOGDATEFMT]")
        parser.add_option(
            "--logging-filter", action="store", dest="logcapture_filters",
            default=env.get('NOSE_LOGFILTER'),
            metavar="FILTER",
            help="Specify which statements to filter in/out. "
                 "By default, everything is captured. If the output is too"
                 " verbose,\nuse this option to filter out needless output.\n"
                 "Example: filter=foo will capture statements issued ONLY to\n"
                 " foo or foo.what.ever.sub but not foobar or other logger.\n"
                 "Specify multiple loggers with comma: filter=foo,bar,baz.\n"
                 "If any logger name is prefixed with a minus, eg filter=-foo,\n"
                 "it will be excluded rather than included. Default: "
                 "exclude logging messages from nose itself (-nose)."
                 " [NOSE_LOGFILTER]\n")
        parser.add_option(
            "--logging-clear-handlers", action="store_true",
            default=False, dest="logcapture_clear",
            help="Clear all other logging handlers")
        parser.add_option(
            "--logging-level", action="store",
            default='INFO', dest="logcapture_level",
            help="Set the log level to capture")

        time_stamp = datetime.datetime.now().strftime("%M%H%d%m%y")
        default_log_file = time_stamp + '.spool'
        parser.add_option("--log-file",
                          dest="filename", action="store",
                          default=env.get("NOSE_LOG_FILE", default_log_file),
                          help=("Name of the log file"))


    def configure(self, options, conf):
        """Configure plugin.
        """
        self.conf = conf
        # Disable if explicitly disabled, or if logging is
        # configured via logging config file
        if not options.logcapture or conf.loggingConfig:
            self.enabled = False
        self.logformat = options.logcapture_format
        self.logdatefmt = options.logcapture_datefmt
        self.clear = options.logcapture_clear
        self.loglevel = options.logcapture_level
        if options.logcapture_filters:
            self.filters = options.logcapture_filters.split(',')
        self.filename = options.filename
        retry_failed = os.environ.get('RERUN', 'None')
        if retry_failed == 'BOTH' or retry_failed == 'LAST':
            self.retry_failed = True


    def setupLoghandler(self):
        # setup our handler with root logger
        root_logger = logging.getLogger()
        if self.clear:
            if hasattr(root_logger, "handlers"):
                for handler in root_logger.handlers:
                    root_logger.removeHandler(handler)
            for logger in list(logging.Logger.manager.loggerDict.values()):
                if hasattr(logger, "handlers"):
                    for handler in logger.handlers:
                        logger.removeHandler(handler)
        # make sure there isn't one already
        # you can't simply use "if self.handler not in root_logger.handlers"
        # since at least in unit tests this doesn't work --
        # LogCapture() is instantiated for each test case while root_logger
        # is module global
        # so we always add new MyMemoryHandler instance
        for handler in root_logger.handlers[:]:
            if isinstance(handler, MyMemoryHandler):
                root_logger.handlers.remove(handler)
        root_logger.addHandler(self.handler)
        # to make sure everything gets captured
        loglevel = getattr(self, "loglevel", "NOTSET")
        root_logger.setLevel(getattr(logging, loglevel))

    def begin(self):
        """Set up logging handler before test run begins.
        """
        self.start()

    def start(self):
        self.handler = MyMemoryHandler(1000, self.logformat, self.logdatefmt,
                                       self.filters)
        self.setupLoghandler()

    def end(self):
        pass

    def beforeTest(self, test):
        """Clear buffers and handlers before test.
        """
        self.setupLoghandler()

        # Initialize dict testIdDic and the begin mark of the test case.
        self.setTestIdDic(test)
        if self.testIdDic != None:
            self.recordCaseStatus("begin")

    def afterTest(self, test):
        """Clear buffers after test.
        """
        #Write the test logs to spool file.
        if self.testIdDic != None:
            self.writeLogs()
            self.recordCaseStatus(self.case_result)

        self.handler.truncate()

    def formatFailure(self, test, err):
        """Add captured log messages to failure output.
        """
        return self.formatError(test, err)

    def formatError(self, test, err):
        """Add captured log messages to error output.
        """

        # When error happened, generate logs.
        self.generateErrMsg(test, err)

        # logic flow copied from Capture.formatError

        test.capturedLogging = records = self.formatLogRecords()
        if not records:
            return err
        ec, ev, tb = err
        return (ec, self.addCaptureToErr(ev, records), tb)

    def formatLogRecords(self):
        format = self.handler.format
        return [safe_str(format(r)) for r in self.handler.buffer]

    def addCaptureToErr(self, ev, records):
        return '\n'.join([safe_str(ev), ln('>> begin captured logging <<')] + \
                         records + \
                         [ln('>> end captured logging <<')])


    def setTestIdDic(self, test):
        """Set the variable testIdDic for other methon to use.
        """
        infoStr = safe_str(test.id)
        beginIndex = 31
        suffixStr = " at 0x"
        findSuf = re.search(suffixStr, infoStr)
        if findSuf == None:
            splitStr = " testMethod="
            findSplit = re.search(splitStr, infoStr)
            if findSplit == None:
                logging.debug("This object of test is not normal, this test won't be logged in the spool file.")
                self.testIdDic = None
                return
            endIndex = -3
        else:
            endIndex = findSuf.start()
            splitStr = " tec=<function "
        infoStr = infoStr[beginIndex:endIndex]
        idL = re.split(splitStr, infoStr)
        if len(idL) != 2:
            logging.debug("This object of test is not normal, this test won't be logged in the spool file.")
            self.testIdDic = None
            return
        else:
            self.case_author = author(test)
            self.testIdDic = {'cName': idL[1], 'cLocation': idL[0]}


    def addSuccess(self, test):
        if self.testIdDic != None:
            self.success_count += 1
            self.case_result = "PASS"
        if ('setup' in self.testIdDic['cName'].lower() or \
            'teardown' in self.testIdDic['cName'].lower() or \
            'cleanup' in self.testIdDic['cName'].lower()) \
                and self.retry_failed and not self.running_failed:
            self.retry_tests.append(test)


    def addFailure(self, test, err):
        self.failure_seen = True
        if self.testIdDic != None:
            self.case_result = "FAIL"
        if self.retry_failed and not self.running_failed:
            self.retry_tests.append(test)


    def addError(self, test, err):
        self.failure_seen = True
        if self.testIdDic != None:
            self.case_result = "ERROR"
        if self.retry_failed and not self.running_failed:
            self.retry_tests.append(test)


    def writeLogs(self):
        """Write logs to log spool file.
        """
        records = '\n'.join(self.formatLogRecords())
        logSpl = open(self.filename, "a")
        logSpl.write(records + '\n')
        logSpl.close()

    def generateErrMsg(self, test, err):
        """Generate error messages through logging.
        """
        ec, ev, tb = err
        # tbmsg = '\n'.join(traceback.format_exception(ec, ev, tb))
        tbmsg = format_exception(err, 'UTF-8')
        err_logs = 'There is an exception at this time:' + '\n' + '\n' + tbmsg + '\n'
        logging.info(err_logs)

        # buffer the error details for summarising the test result. If self.testIdDic == None, just ignore the errors.
        if self.testIdDic != None:
            # buffer the error logs in special format.
            current_time = datetime.datetime.now().strftime("%H:%M:%S,%f")
            case_name = '##  CASE NAME: ' + self.testIdDic['cName'].upper() + '(' + self.testIdDic['cLocation'] + ')' + \
                        '\n' + '##  Detail error symptom:' + '\n'
            err_logs_formatted = '-' * 70 + '\n' + case_name + '......' + '\n' + current_time + ': ' + err_logs
            self.error_details += err_logs_formatted


    def finalize(self, result):
        """Write the test summary to log spool file.
        """
        total_run_counts = result.testsRun
        fail_counts = len(result.failures)
        error_counts = total_run_counts - self.success_count - fail_counts
        pass_counts = self.success_count
        logSpl = open(self.filename, "r+")
        # Search the GMS and appliance version.
        log_lines = logSpl.readlines()
        gms_ver = None
        app_ver = None
        for line in log_lines:
            if gms_ver == None:
                gms_result = re.search('(GMS version is: ([0-9._]+))', line)
                if gms_result != None:
                    gms_ver = gms_result.group(2)
            if app_ver == None:
                app_result = re.search('(Appliance version is: ([0-9._]+))', line)
                if app_result != None:
                    app_ver = app_result.group(2)
            if gms_ver != None and app_ver != None:
                break
        del log_lines
        version_info = ''
        if gms_ver != None:
            version_info = 'GMS ' + gms_ver
        if app_ver != None:
            if version_info == '':
                version_info = 'VXOA ' + app_ver
            else:
                version_info = version_info + ' VXOA ' + app_ver
        print(('\n\n\n' + '#' * 27 + "  Test Summary  " + '#' * 27 + '\n'))
        logSpl.write('\n\n\n' + '#' * 27 + "  Test Summary  " + '#' * 27 + '\n\n')
        print((result.separator1 + '\n' + self.test_summary + result.separator2))
        logSpl.write(result.separator1 + '\n' + self.test_summary + result.separator2 + '\n')
        print((version_info + ', Tests: ' + str(total_run_counts) + ', Pass: ' + str(pass_counts) + ', Fail: ' + str(
            fail_counts) + ', Error: ' + str(error_counts)))
        logSpl.write(version_info + ', Tests: ' + str(total_run_counts) + ', Pass: ' + str(pass_counts) + ', Fail: ' + str(
            fail_counts) + ', Error: ' + str(error_counts))

        # Write detail errors information to log file.
        if self.error_details != '':
            logSpl.write('The details of errors happened during the test are:' + '\n' + self.error_details)
        logSpl.close()
        if self.retry_failed:
            logging.info("Waiting for 60 secs before retrying failed testcases.")
            time.sleep(60)
            if self.failure_seen:
                logging.info("\n################## Retrying Failed Testcases Again ##################\n")
                self.retry_failedcases()


    def recordCaseStatus(self, status):
        """Record case status in log spool file. The status maybe beginning, PASS, FAIL or Error.
        """
        if status == "begin":
            statusName = "STATUS"
            statusValue = "TEST BEGINNING:"
        elif status == "PASS":
            statusName = "RESULT"
            statusValue = "PASS"
        elif status == "FAIL":
            statusName = "RESULT"
            statusValue = "FAIL"
        else:
            statusName = "RESULT"
            statusValue = "ERROR"

        # Collect the test reuslt for every case to write them into spool file using the below format.
        if status != "begin":
            l1 = self.testIdDic['cLocation'].split('.')
            case_name = l1[-1].replace('Test', 'test')
            author = self.case_author
            result = statusValue.capitalize()
            first_pads_count = 50 - len(case_name)
            second_pads_count = 15 - len(author)
            self.test_summary += case_name + ' ' * first_pads_count + author + ' ' * second_pads_count + result + '\n'

        logSpl = open(self.filename, "a")
        skinMark = '#' * 70
        logSpl.write(
            "\n%s\n#\n#  CASE NAME: %s(%s)\n" % (skinMark, self.testIdDic['cName'].upper(), self.testIdDic['cLocation']))
        logSpl.write("#  CASE %s: %s\n#\n%s\n" % (statusName, statusValue, skinMark))
        logSpl.close()

    def retry_failedcases(self):
        self.running_failed = True

        config = Config()
        testRunner = TextTestRunner(stream=config.stream, verbosity=1, config=config)
        testname_len = 50
        for test in self.retry_tests:
            self.setTestIdDic(test)
            # testName = self.testIdDic['cName'].lower()
            l1 = self.testIdDic['cLocation'].split('.')
            testName = l1[-1].replace('Test', 'test')
            if len(testName) > testname_len:
                testname_len = len(testName)
            logging.info("\n################## Retrying Testcase %s ##################\n" % testName)
            result = testRunner.run(test)
            time.sleep(2)
            if result.wasSuccessful():
                self.retry_result[testName] = "PASSED"
                self.retry_success += 1
            else:
                self.retry_result[testName] = "FAILED"
            if ('setup' in testName.lower() or 'setup' in self.testIdDic['cName'].lower()) \
                    and self.retry_result[testName] == 'FAILED':
                logging.error("Setup testcase execution Failed, no more testcases will be run")
                break
        time.sleep(5)
        print("\n################### RETRY FAILED CASES TEST SUMMARY #####################\n")
        for test in self.retry_tests:
            self.setTestIdDic(test)
            l1 = self.testIdDic['cLocation'].split('.')
            testName = l1[-1].replace('Test', 'test')
            if testName in self.retry_result:
                print(testName + ' ' * (testname_len + 5 - len(testName)) + ": " + self.retry_result[testName])
            else:
                print(testName + ' ' * (testname_len + 5 - len(testName)) + ": Not Run")
        print("#########################################################################")
        print(str(self.retry_success) + " testcases passed in rerun")
        print(str(len(self.retry_tests) - self.retry_success) + " testcases failed in rerun")

