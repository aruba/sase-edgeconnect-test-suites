import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.sessMgmt,
    pytest.mark.TestSessMgmtCancelChange
]
class TestSessMgmtCancelChange(unittest.TestCase):
    """
    sel-493:Verify button "Cancel" works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_sessMgmtCancelChange(self):
        self.asm = asm = AdminSessionMgmt()
        self.step.genStep('Get the all the configuration of this page.')
        ipb_al = asm.be.inputbox(ui_name=asm.el['inputbox al'])
        org_cfg = [ipb_al.value]
        ipb_ms = asm.be.inputbox(ui_name=asm.el['inputbox ms'], ignore_hidden=True)
        org_cfg.append(ipb_ms.value)
        radio_http = asm.be.radiobutton(ui_name=asm.el['radiobutton web_pro'], num=2)
        org_cfg.append(radio_http.value)
        radio_https = asm.be.radiobutton(ui_name=asm.el['radiobutton web_pro'], num=1)
        org_cfg.append(radio_https.value)
        radio_both = asm.be.radiobutton(ui_name=asm.el['radiobutton web_pro'], num=3)
        org_cfg.append(radio_both.value)
        
        self.step.genStep('Switch web protocol to "HTTP" or "Both".')
        if radio_both.value == True:
            radio_http.set(True)
        else:
            radio_both.set(True)
            
        self.step.genStep('Verify the status of buttons are all enabled.')
        btn_apply = asm.be.button(ui_name=asm.el['button def_apply'])
        btn_cancel = asm.be.button(ui_name=asm.el['button def_cancel'], ignore_hidden=True)
        assert_true(btn_apply.is_enabled())
        assert_true(btn_cancel.is_enabled()) 
        
        self.step.genStep('Click cancel button and verify the change is restored.')
        btn_cancel.click(0.5)
        assert_equal(org_cfg, [ipb_al.value, ipb_ms.value, radio_http.value, radio_https.value, radio_both.value])
        
        self.step.genStep('Verify the status of buttons are all disabled.')
        assert_false(btn_apply.is_enabled())
        assert_false(btn_cancel.is_enabled())
        
        self.step.genStep('Input an upper or lower range value(random choose) to input box "%s".' % asm.el['inputbox ms'])
        ms_val = random.choice(self.drive_data['max_ses_range'])
        ipb_ms.set(ms_val)
        org_cfg.pop(1)
        org_cfg.insert(1, ms_val)
        
        self.step.genStep('Verify the status of buttons are all enabled.')
        assert_true(btn_apply.is_enabled())
        assert_true(btn_cancel.is_enabled()) 
        
        self.step.genStep('Apply it and verify the successful message is shown.')
        btn_apply.click(0.5)
        asm.waitWaitingDialogInvisiable()
        assert_true(asm.be.text(ui_name=asm.be.el['common_element']['text successful_msg']).is_displayed())
        
        self.step.genStep('Verify the status of buttons are all disabled.')
        assert_false(btn_apply.is_enabled())
        assert_false(btn_cancel.is_enabled())
        
        self.step.genStep('Change all the configuration randomly.')
        ms_val = random.choice(self.drive_data['max_ses_range'])
        ipb_ms.set(ms_val)
        al_val = random.choice(self.drive_data['timeout_range'])
        ipb_al.set(al_val)
        random.choice([radio_http, radio_https, radio_both]).set(True)
        
        self.step.genStep('Verify the status of buttons are all enabled.')
        assert_true(btn_apply.is_enabled())
        assert_true(btn_cancel.is_enabled()) 
        
        self.step.genStep('Click cancel button and verify the change is restored.')
        btn_cancel.click(0.5)
        assert_equal(org_cfg, [ipb_al.value, ipb_ms.value, radio_http.value, radio_https.value, radio_both.value])
        
    def tearDown(self):
        try:
            self.step.genStep('Restore the configuration.')
            asm = self.asm
            asm.be.inputbox(ui_name=asm.el['inputbox al']).set(0)
            asm.be.inputbox(ui_name=asm.el['inputbox ms'], ignore_hidden=True).set(self.drive_data['max_ses_range'][1])
            asm.be.radiobutton(ui_name=asm.el['radiobutton web_pro'], num=3).set(True)
            asm.be.button(ui_name=asm.el['button def_apply']).click(0.5)
            asm.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
