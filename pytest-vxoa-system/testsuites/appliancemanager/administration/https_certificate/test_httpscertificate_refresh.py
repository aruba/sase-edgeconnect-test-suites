import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.httpscertificate,
    pytest.mark.test_httpscertificate_refresh
]
class TestHTTPSCertificateRefresh(unittest.TestCase):
    """
    sel-1388:Verify the function of button "Refresh" works well
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = AdminHTTPSCertificate()
        
    def test_HTTPSCertificateRefresh(self):
        self.step.genStep("Click on button Refresh.")
        self.page.be.button(ui_name=self.page.el['button refresh']).click()
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify update label is blank.")
        assert_equal(self.page.be.icon(attr=self.page.el['icon update']).text, '')
        
        self.step.genStep("Wait for 2 minutes.")
        time.sleep(120)
        
        self.step.genStep("Verify update label is changed to '2 mins'.")
        assert_equal(self.page.be.icon(attr=self.page.el['icon update']).text, '2 mins')
        
        self.step.genStep("Click on button Refresh again.")
        self.page.be.button(ui_name=self.page.el['button refresh']).click()
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify update label is changed to blank again.")
        assert_equal(self.page.be.icon(attr=self.page.el['icon update']).text, '')
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
