import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.ipsec_pre_shared_key_rotation,
    pytest.mark.test_IpsecPresharedKeyRotationtab_verify_cancel
]
class TestIpsecPresharedKeyRotationtabVerfiyCancel(unittest.TestCase):
    """
    Verify Ipsec Preshared KeyRotationtab cancel function
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()      
        self.report = IpsecPresharedKeyRotationtab()

    def test_IpsecPresharedKeyRotationtabVerfiyCancel(self):
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.step.genStep("check the enable status and run the steps")
        if self.report.be.checkbox(ui_name=self.report.el['checkbox enable']).value == True:
            self.report.be.checkbox(ui_name=self.report.el['checkbox enable']).set(False)
            self.report.be.button(ui_name=self.report.el['button save']).click(1)
            self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
        self.report.be.checkbox(ui_name=self.report.el['checkbox enable']).set(True)
        self.report.be.button(ui_name=self.report.el['button cancel']).click(1)
        
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.step.genStep("check the status is not changed")
        assert_equal(self.report.be.checkbox(ui_name=self.report.el['checkbox enable']).value,False)
        
        self.report.be.button(ui_name=self.report.el['button cancel'], section=self.report.be.icon(attr=self.report.el['icon mi_dialog'], num=1).xpath).click(2)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

