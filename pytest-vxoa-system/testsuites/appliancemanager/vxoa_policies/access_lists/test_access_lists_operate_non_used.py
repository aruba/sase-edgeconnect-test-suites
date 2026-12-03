import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.TestAccessListsOperateNonUsed
]
class TestAccessListsOperateNonUsed(unittest.TestCase):
    """
    Verify user can add/delete/rename non-used ACL
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.acl = Acl()
    
    def __btnStatWithChange(self):
        self.step.genStep('Apply and Cancel buttons are enabled')
        for btn in [self.acl.be.button(ui_name=self.acl.el['button def_apply']), self.acl.be.icon(attr=self.acl.el['icon cancel'])]:
            self.acl.be.wait(10).until(self.acl.be.ec.element_to_be_clickable(btn.xpath))
            assert_true(btn.is_enabled())
        
    def __btnStatWithoutChange(self):
        self.step.genStep('Message "%s" is displayed' % self.acl.el['text successful_msg'])
        msg_bar_xpath = self.acl.be.icon(attr=self.acl.be.el['common_element']['icon global_msg']).xpath
        self.acl.be.wait(5).until(self.acl.be.ec.text_to_be_present_in_element(msg_bar_xpath, self.acl.el['text successful_msg']))
        assert_true(self.acl.be.text(ui_name=self.acl.el['text successful_msg']).is_displayed())
        self.step.genStep('Apply and Cancel buttons are disabled')
        for btn in [self.acl.be.button(ui_name=self.acl.el['button def_apply']), self.acl.be.icon(attr=self.acl.el['icon cancel'])]:
            self.acl.be.wait(10).until_not(self.acl.be.ec.element_to_be_clickable(btn.xpath))
            assert_false(btn.is_enabled())

    def test_AccessListsOperateNonUsed(self):
        name = genRandomChar('alphabet', 8)
        new_name = genRandomChar('alphabet', 8)
        self.step.genStep('Add ACL')
        self.acl.be.button(ui_name=self.acl.el['button def_add_acl']).click(1)
        self.acl.be.inputbox(ui_name=self.acl.el['inputbox acl_name'], ignore_hidden=True).set(name)
        self.acl.be.button(ui_name=self.acl.el['button add']).click(1)
        self.acl.be.button(ui_name=self.acl.el['button def_add_entry']).click()
        self.__btnStatWithChange()
        
        self.step.genStep('Click Apply')
        self.acl.be.button(ui_name=self.acl.el['button def_apply']).click()
        self.acl.waitWaitingDialogInvisiable()
        self.__btnStatWithoutChange()
        
        self.step.genStep('The ACL is added successfully and the name is in the list')
        assert_true(name in list(self.acl.parseACLRest().keys()))
        assert_equal(name, self.acl.be.select(comment='ACL Name').value)
        
        self.step.genStep('Rename the ACL')
        self.acl.be.button(ui_name=self.acl.el['button def_rename_acl']).click(1)
        self.acl.be.inputbox(ui_name=self.acl.el['inputbox acl_name'], ignore_hidden=True).set(new_name)
        self.acl.be.button(ui_name=self.acl.el['button rename']).click(1)
        self.__btnStatWithChange()
        
        self.step.genStep('Click Apply')
        self.acl.be.button(ui_name=self.acl.el['button def_apply']).click()
        self.acl.waitWaitingDialogInvisiable()
        self.__btnStatWithoutChange()
        
        self.step.genStep("The ACL is reanmed successfully. And the new name is in the list, the old name isn't in")
        assert_true(new_name in list(self.acl.parseACLRest().keys()))
        assert_true(name not in list(self.acl.parseACLRest().keys()))
        assert_equal(new_name, self.acl.be.select(comment='ACL Name').value)
        assert_true(name not in self.acl.be.select(comment='ACL Name').options)
        
        self.step.genStep('Delete the ACL')
        self.acl.be.button(ui_name=self.acl.el['button def_del_acl']).click(1)
        self.acl.be.button(ui_name=self.acl.el['button del'], section=self.acl.be.icon(attr=self.acl.el["icon del_dialog"], ignore_hidden=True).loc).click(1)
        self.__btnStatWithChange()
        
        self.step.genStep('Click Apply')
        self.acl.be.button(ui_name=self.acl.el['button def_apply']).click()
        self.acl.waitWaitingDialogInvisiable()
        self.__btnStatWithoutChange()
        
        self.step.genStep('The ACL is deleted successfully and the new name is not in the list any more')
        assert_true(new_name not in list(self.acl.parseACLRest().keys()))
        assert_true(new_name not in self.acl.be.select(comment='ACL Name').options)
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
