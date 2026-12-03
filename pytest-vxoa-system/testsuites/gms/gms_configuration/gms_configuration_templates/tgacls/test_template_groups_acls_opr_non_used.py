import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgacls,
    pytest.mark.TestTGACLsOprNonUsed
]
class TestTGACLsOprNonUsed(unittest.TestCase):
    """
    Verify user can add/delete/rename non-used ACL
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
    
    def __verifyBtnStat(self, stats):
        self.step.genStep('Verify button/icon save, saveas, cancel status is: %s' % stats)
        assert_equal(self.tg.be.button(ui_name=self.tgels['button save']).is_enabled(), stats[0])
        assert_equal(self.tg.be.button(ui_name=self.tgels['button saveas']).is_enabled(), stats[1])
        assert_equal(self.tg.be.button(ui_name=self.tgels['button cancel']).is_enabled(), stats[2])
        
    def test_TGACLsOprNonUsed(self):
        tg = self.tg
        els = tg.be.el['gms_template_acls']
        self.tgels = tgels = tg.be.el['gms_templates']
        temp = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group '%s'" % temp)
        tg.addTempGroup(temp)
        self.__verifyBtnStat([False, True, False])
        
        self.step.genStep("Switch to '%s' template" % tgels["link tn_acls"])
        tg.switchTemplate(tgels["link tn_acls"])
        
        self.__verifyBtnStat([True, True, True])
        
        self.step.genStep('Click Add Acl to Add an Acl and click Save')
        name = genRandomChar('alphabet', 8)
        tg.be.button(ui_name=els['button add_acl']).click(2)
        tg.be.inputbox(ui_name=els['inputbox acl_name'], ignore_hidden=True).set(name)
        tg.be.button(ui_name=els['button add']).click(2)
        tg.be.button(ui_name=tgels['button save']).click()
        tg.waitWaitingDialogInvisiable()
        
        self.step.genStep('The new Acl can be added successfully and the name is in the Acls list.')
        assert_equal(name, tg.be.select(section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).value)
        self.__verifyBtnStat([False, True, False])
        
        self.step.genStep('Click Rename Acl to rename the Acl and click Save.')
        new_name = genRandomChar('alphabet', 8)
        tg.be.button(ui_name=els['button rename_acl']).click(2)
        tg.be.inputbox(ui_name=els['inputbox acl_name'], ignore_hidden=True).set(new_name)
        tg.be.button(ui_name=els['button rename']).click(2)
        tg.be.button(ui_name=tgels['button save']).click()
        tg.waitWaitingDialogInvisiable()
        
        self.step.genStep('The Acl can be renamed successfully and the new name is in the Acls list and the old name not.')
        assert_true(name not in tg.be.select(section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).options)
        assert_true(new_name in tg.be.select(section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).options)
        
        self.step.genStep('Click Delete Acl to delete the Acl just created and click Save.')
        tg.be.select(section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).set(new_name)
        tg.be.button(ui_name=els['button del_acl']).click(2)
        tg.be.button(ui_name=tgels['button save']).click()
        tg.waitWaitingDialogInvisiable()
        
        self.step.genStep('The Acl is deleted successfully and the name is not in the Acls list any more.')
        assert_true(new_name not in tg.be.select(section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).options)
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
