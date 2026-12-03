import sys
import os
import logging
import warnings
import traceback
import urllib.error
import json
from testcase_helper import TestCaseHelper


# SkipTest, _ExpectedFailure and _UnexpectedSuccess are adapted from the Python 2
# SkipTest, _ExpectedFailure and _UnexpectedSuccess in
# unittest/case.py which are no longer available in Python 3.
class SkipTest(Exception):
    """
    Raise this exception in a test to skip it.

    Usually you can use TestCase.skipTest() or one of the skipping decorators
    instead of raising this directly.
    """
    pass

class _ExpectedFailure(Exception):
    """
    Raise this when a test is expected to fail.

    This is an implementation detail.
    """

    def __init__(self, exc_info):
        super(_ExpectedFailure, self).__init__()
        self.exc_info = exc_info

class _UnexpectedSuccess(Exception):
    """
    The test was supposed to fail, but it didn't!
    """
    pass



class TestCase(TestCaseHelper):
    def execute_test(self, testMethod=None, result=None, count=0):
        if count > 1:
            logging.error("Previous run failed, Attempting executing testcase again.\nRERUN #" + str(count-1))
        success = False
        tearDown_ran = False
        try:
            self.setUp()
            # Added by Ecorg
            self.check_snapshots_errors_before()
            # Added by Ecorg
        except SkipTest as e:
            self._addSkip(result, str(e))
        except KeyboardInterrupt:
            raise
        except:
            if count == self.ATTEMPTS:
                result.addError(self, sys.exc_info())
            else:
                ec, ev, tb = sys.exc_info()
                tbmsg = '\n'.join(traceback.format_exception(ec, ev, tb))
                err_logs = 'There is an exception at this time:' + '\n' + '\n' + tbmsg + '\n'
                logging.error(err_logs)
        else:
            try:
                testMethod()
            except KeyboardInterrupt:
                raise
            except self.failureException:
                if count == self.ATTEMPTS:
                    result.addFailure(self, sys.exc_info())
                else:
                    ec, ev, tb = sys.exc_info()
                    tbmsg = '\n'.join(traceback.format_exception(ec, ev, tb))
                    err_logs = 'There is an exception at this time:' + '\n' + '\n' + tbmsg + '\n'
                    logging.error(err_logs)
            except _ExpectedFailure as e:
                addExpectedFailure = getattr(result, 'addExpectedFailure', None)
                if addExpectedFailure is not None:
                    addExpectedFailure(self, e.exc_info)
                else:
                    warnings.warn("TestResult has no addExpectedFailure method, reporting as passes",
                                  RuntimeWarning)
                    result.addSuccess(self)
            except _UnexpectedSuccess:
                addUnexpectedSuccess = getattr(result, 'addUnexpectedSuccess', None)
                if addUnexpectedSuccess is not None:
                    addUnexpectedSuccess(self)
                else:
                    warnings.warn("TestResult has no addUnexpectedSuccess method, reporting as failures",
                                  RuntimeWarning)
                    result.addFailure(self, sys.exc_info())
            except SkipTest as e:
                self._addSkip(result, str(e))
            except:
                if count == self.ATTEMPTS:
                    exc_type, exc_value, exc_tb = sys.exc_info()
                    logging.error(f"There is an exception at this time: \n {str(exc_value)} \n")
                    result.addError(self, sys.exc_info())
                else:
                    ec, ev, tb = sys.exc_info()
                    tbmsg = '\n'.join(traceback.format_exception(ec, ev, tb))
                    err_logs = 'There is an exception at this time:' + '\n' + '\n' + tbmsg + '\n'
                    logging.error(err_logs)
            else:
                success = True

            try:
                self.success = success
                self.check_snapshots_errors_after()
                # Validating and failing the testcases after running it completely,
                # instead of failing it at the beginning to avoid missing setup tetsscript execution
                # which are usually the first case to execute, because of any lingering snapshot on appliance
                if (hasattr(self, 'skip_errors') and self.skip_errors == True) \
                        or (hasattr(self, 'skip_errors_before') and self.skip_errors_before == True ) \
                        or self.CHECK_SNAPSHOT_AND_LOG_ERRORS == "DISABLED":
                    logging.info("Skipped snapshot check before executing the testcase, "
                                 "as either skip_error/skip_error_before was set to TRUE or "
                                 "environment variable CHECK_SNAPSHOT_AND_LOG_ERRORS was set to DISABLED")
                else:
                    assert self.snapshot_found_before == False, self.snapshot_errmsg_before

                tearDown_ran = True
                self.tearDown()
            except KeyboardInterrupt:
                raise
            except:
                if not tearDown_ran:
                    self.tearDown()
                if count == self.ATTEMPTS:
                    result.addError(self, sys.exc_info())
                else:
                    ec, ev, tb = sys.exc_info()
                    tbmsg = '\n'.join(traceback.format_exception(ec, ev, tb))
                    err_logs = 'There is an exception at this time:' + '\n' + '\n' + tbmsg + '\n'
                    logging.error(err_logs)
                success = False
            finally:
                self.closespsessions()


        cleanUpSuccess = self.doCleanups()
        success = success and cleanUpSuccess
        if success:
            result.addSuccess(self)
        return success

    def run(self, result=None):
        self.set_env()
        orig_result = result
        if result is None:
            result = self.defaultTestResult()
            startTestRun = getattr(result, 'startTestRun', None)
            if startTestRun is not None:
                startTestRun()

        self._resultForDoCleanups = result
        result.startTest(self)

        testMethod = getattr(self, self._testMethodName)
        if (getattr(self.__class__, "__unittest_skip__", False) or
                getattr(testMethod, "__unittest_skip__", False)):
            # If the class or method was skipped.
            try:
                skip_why = (getattr(self.__class__, '__unittest_skip_why__', '')
                            or getattr(testMethod, '__unittest_skip_why__', ''))
                self._addSkip(result, skip_why)
            finally:
                result.stopTest(self)
            return
        try:
            count = 1
            while count <= self.ATTEMPTS:
                if(self.execute_test(testMethod=testMethod, result=result, count=count)):
                    break
                count += 1
        finally:
            result.stopTest(self)
            if orig_result is None:
                stopTestRun = getattr(result, 'stopTestRun', None)
                if stopTestRun is not None:
                    stopTestRun()

