import pytest
from api.common.apmgm_dependency import *
import re,random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.logviewer,
    pytest.mark.test_logviewer_validation
]
class TestLogViewerValidation(unittest.TestCase):
    """
    Validation test for Log Viewer
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_LogViewerValidation(self):
        self.page = SupportLogViewer()
        self.step.genStep("Get original values")
        self.dat = self.page.be.inputbox(ui_name=self.page.el['inputbox def_end_date'], axes='following-sibling', ignore_hidden=True)
        self.rcd = self.page.be.inputbox(ui_name=self.page.el['inputbox def_records'], axes='following-sibling', ignore_hidden=True)
        self.bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        
        self.step.genStep("Set invalid value to date")
        for n in range(1,10):
            val = ''.join([random.choice('0123456789/') for x in range(n)])
            self.step.genInfo("Input value: %s" % val)
            self.dat.set(val + '\ue007')
            time.sleep(1)
            assert_true(self.bar.is_displayed())
            assert_equal(self.bar.text, self.page.el['text invalid_date'])
        self.dat.set(time.strftime("%m/%d/%Y", time.gmtime()))
        
        self.step.genStep("Set invalid value to records")
        for val in negValue("number",[1,10000],True):
            self.step.genInfo("Input value: %s" % val)
            self.rcd.set(str(val) + '\ue007')
            time.sleep(1)
            assert_true(self.bar.is_displayed())
            assert_equal(self.bar.text, self.page.el['text invalid_record'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
