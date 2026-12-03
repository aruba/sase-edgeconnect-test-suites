import pytest
from api.common.gms_dependency import *
import time
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.common_tg,
    pytest.mark.test_switch_grp_tmp_selected
]
class TestSwitchGrpSelectedTmp(unittest.TestCase):
    """
    Verify selected template should be maintained when switching template groups
    author: xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        menu = Menu()
        self.tg = TemplateGroups()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        
    def test_switchGrpSelectedTmp(self):
        tg = self.tg
        self.step.genStep("Switch to one template.")
        active_tmp = random.choice(list(tg.be.dict_filter(tg.el,['link tn_']).values()))
        tg.switchTemplate(active_tmp)
        
        groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Click 'Save As' button and input new group name(%s)." % groupname)
        tg.be.button(ui_name=tg.el['button saveas']).click(1)
        tg.be.inputbox(ui_name=tg.el['inputbox tg_name']).set(groupname)
        tg.be.button(ui_name=tg.el['button save'], section=tg.el['section createtg']).click(3)
        tg.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify the active template is kept")
        assert_equal(active_tmp, tg.activeTemplate())
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
