import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.sessMgmt,
    pytest.mark.TestSessMgmtNegVal
]
class TestSessMgmtNegVal(unittest.TestCase):
    """
    sel-494: Negative validation test for all input boxes.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_sessMgmtNegVal(self):
        asm = AdminSessionMgmt()
        self.step.genStep('Generate test data of negitive validation test for input box "%s".' % asm.el['inputbox al'])
        el = asm.el
        inval_dt = []
        inval_al = [[genRandomChar(length=1), el['text err_al_msg1']]]
        inval_al.append([random.choice(self.drive_data['timeout_range'])])
        inval_al.append(['\ue007', el['text err_al_msg1']])
        inval_al.append([int(self.drive_data['timeout_range'][1])+1, el['text err_al_msg2']])
        inval_al.append([random.choice(self.drive_data['timeout_range'])])
        ipb_al = asm.be.inputbox(ui_name=asm.el['inputbox al'])
        inval_dt.append([ipb_al, inval_al])
        
        self.step.genStep('Generate test data of negitive validation test for input box "%s".' % asm.el['inputbox ms'])
        inval_ms = [[genRandomChar(length=1), el['text err_ms_msg1']]]
        inval_ms.append([random.choice(self.drive_data['max_ses_range'])])
        inval_ms.append(['\ue007', el['text err_ms_msg1']])
        inval_ms.append([random.choice([int(self.drive_data['max_ses_range'][0])-1, int(self.drive_data['max_ses_range'][1])+1]), el['text err_ms_msg2']])
        inval_ms.append([random.choice(self.drive_data['max_ses_range'])])
        ipb_ms = asm.be.inputbox(ui_name=asm.el['inputbox ms'], ignore_hidden=True)
        inval_dt.append([ipb_ms, inval_ms])
        
        btn_apply = asm.be.button(ui_name=asm.el['button def_apply'])
        btn_cancel = asm.be.button(ui_name=asm.el['button def_cancel'], ignore_hidden=True)
        for ipb in inval_dt:
            for i in ipb[1]:
                self.step.genStep('Input value "%s" to inputbox.' % i[0])
                ipb[0].set(i[0])
                if len(i) == 2:
                    self.step.genStep('Verify error message "%s" is given.' % i[1])
                    time.sleep(1.5)
                    assert_true(asm.be.text(ui_name=i[1]).is_displayed())
                    self.step.genStep('Verify button apply is disabled and cancel is enabled.')
                    assert_true(btn_cancel.is_enabled())
                    assert_false(btn_apply.is_enabled())
                else:
                    self.step.genStep('Verify all error message is concealed.')
                    time.sleep(1.5)
                    assert_false(asm.be.icon(attr=asm.be.el['common_element']['icon global_msg']).is_displayed())
                    self.step.genStep('Verify buttons apply and cancel are enabled.')
                    assert_true(btn_cancel.is_enabled())
                    assert_true(btn_apply.is_enabled())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
