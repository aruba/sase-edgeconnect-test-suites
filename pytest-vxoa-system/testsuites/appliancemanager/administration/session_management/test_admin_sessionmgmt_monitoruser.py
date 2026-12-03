import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.SessionMgmt,
    pytest.mark.TestMonitorWeb,
    pytest.mark.monitoruser
]
class TestMonitorWeb(unittest.TestCase):
    """
    Verify web page 'Administration - Session Management ' works well in monitor mode. 
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        user_name = self.drive_data['monitor_account'][0]
        passwd = self.drive_data['monitor_account'][1]
        assert_true(Login().login(user_name, passwd))
        self.btn_apply = self.drive_data['buttons'][0]
    
    def __verifyMonitorBehavior(self):
        self.btn_apply.click(0.5)
        self.asm.waitWaitingDialogInvisiable()
        assert_true(self.asm.be.text(ui_name=self.asm.be.el['common_element']['text no_permission']).is_displayed())
        self.btn_cancel.click(0.5)
    
    def test_monitorWeb(self):
        self.step.genStep('Set "Auto Logout" randomly.')
        asm = self.asm = AdminSessionMgmt()
        al_val= random.randint(int(self.drive_data['timeout_range'][0]), int(self.drive_data['timeout_range'][1]))
        ipb_al = asm.be.inputbox(ui_name=asm.el['inputbox al'])
        ipb_al.set(al_val)
        
        self.step.genStep('Click apply and verify the error message is right.')
        self.btn_apply = asm.be.button(ui_name=asm.el['button def_apply'])
        self.btn_cancel = asm.be.button(ui_name=asm.el['button def_cancel'])
        self.__verifyMonitorBehavior()
        
        self.step.genStep('Set "Max Session" randomly.')
        ms_val = random.randint(int(self.drive_data['max_ses_range'][0]), int(self.drive_data['max_ses_range'][1]))
        ipb_ms = asm.be.inputbox(ui_name=asm.el['inputbox ms'], ignore_hidden=True)
        ipb_ms.set(ms_val)
        
        self.step.genStep('Click apply and verify the error message is right.')
        self.__verifyMonitorBehavior()
        
        self.step.genStep('Set the protocol randomly.')
        radio_https = asm.be.radiobutton(ui_name=asm.el['radiobutton web_pro'], num=1)
        time.sleep(5)
        radio_http = asm.be.radiobutton(ui_name=asm.el['radiobutton web_pro'], num=2)
        time.sleep(5)
        radio_both = asm.be.radiobutton(ui_name=asm.el['radiobutton web_pro'], num=3)
        time.sleep(5)
        rdos = [radio_https, radio_http, radio_both]
        for rdo in rdos:
            if rdo.value == True:
                rdos.remove(rdo)
        random.choice(rdos).set(True)
        
        self.step.genStep('Click apply and verify the error message is right.')
        self.btn_apply.click(0.5)
        asm.be.button(ui_name=asm.el['button ok'], section=asm.be.icon(attr=asm.el['icon confirm_buttonset']).loc).click(0.5)
        asm.waitWaitingDialogInvisiable()
        assert_true(asm.be.text(ui_name=asm.be.el['common_element']['text no_permission']).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
