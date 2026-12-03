import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.httpscertificate,
    pytest.mark.test_httpscertificate_cancel
]
class TestHTTPSCertificateCancel(unittest.TestCase):
    """
    sel-1415:Verify the function of button "Cancel" works well
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = AdminHTTPSCertificate()
        self.certs = self.drive_data['certs']
        self.certs_encryped = self.drive_data['certs_encryped']
        self.passphrase = self.drive_data['passphrase'][0]
    
    def __verify(self, radio_status, certs, status):
        self.self = self.page.be.radiobutton(ui_name=self.page.el['radiobutton def_self'])
        self.custom = self.page.be.radiobutton(ui_name=self.page.el['radiobutton def_custom'])
        self.issuer = self.page.be.icon(attr=self.page.el['icon issuer'],num=2)
        self.issued_to = self.page.be.icon(attr=self.page.el['icon issued_to'],num=2)
        self.apply_btn = self.page.be.button(ui_name=self.page.el['button apply'])
        self.cancel_btn = self.page.be.button(ui_name=self.page.el['button cancel'],section=self.apply_btn.loc.find_element_by_xpath(".."))
        self.step.genInfo("Verify radio buttons %s, %s status is %s." % (self.page.el['radiobutton def_self'], self.page.el['radiobutton def_custom'], radio_status))
        assert_equal(self.self.value, radio_status[0])
        assert_equal(self.custom.value, radio_status[1])
        self.step.genInfo("Verify text for labels 'Issuer', 'Issued to' are %s, %s." % (certs[0], certs[1]))
        assert_equal(self.issuer.text, certs[0])
        assert_equal(self.issued_to.text, certs[1])
        self.step.genInfo("Verify status for buttons Apply and Cancel is %s." % status)
        assert_equal(self.apply_btn.is_enabled(), status[0])
        assert_equal(self.cancel_btn.is_enabled(), status[1])
        
    def test_HTTPSCertificateCancel(self):
        self.step.genStep("Upload custom certificates.")
        self.page.addCustomCert(self.certs)
        self.page.be.button(ui_name=self.page.el['button add_dlg_add']).click()
        self.page.waitWaitingDialogInvisiable()
        
        self.__verify([False, True], self.certs, [True, True])
        
        self.step.genStep("Click on button Cancel.")
        self.cancel_btn.click()
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify all changes are reverted.")
        self.__verify([True, False], ['', ''], [False, False])
        
        self.step.genStep("Re-add the custom certificates and click on button Refresh.")
        self.page.addCustomCert(self.certs)
        self.page.be.button(ui_name=self.page.el['button add_dlg_add']).click()
        self.page.waitWaitingDialogInvisiable()
        self.page.be.button(ui_name=self.page.el['button refresh']).click()
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify all changes are reverted.")
        self.__verify([True, False], ['', ''], [False, False])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
