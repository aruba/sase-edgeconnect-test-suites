import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.TestAccessListsCancel
]
class TestAccessListsCancel(unittest.TestCase):
    """
    Verify the function of button 'Cancel' works well
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.acl = Acl()
        
    def test_AccessListsCancel(self):
        name = genRandomChar('alphabet', 8)
        new_name = genRandomChar('alphabet', 8)
        self.step.genStep('Add an ACL')
        self.acl.be.button(ui_name=self.acl.el['button def_add_acl']).click(1)
        self.acl.be.inputbox(ui_name=self.acl.el['inputbox acl_name'], ignore_hidden=True).set(name)
        self.acl.be.button(ui_name=self.acl.el['button add']).click()
        
        self.step.genStep('The ACL added successfully and the name is in the list. Cancel button is enabled.')
        assert_true(name in self.acl.be.select(comment='ACL Name').options)
        assert_true(self.acl.be.icon(attr=self.acl.el['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel')
        self.acl.be.icon(attr=self.acl.el['icon cancel']).click(1)
        
        self.step.genStep('The ACL name is not in the list. Apply and Cancel are disabled.')
        assert_true(name not in self.acl.be.select(comment='ACL Name').options)
        assert_false(self.acl.be.icon(attr=self.acl.el['icon cancel']).is_enabled())
        
        self.step.genStep('Add an ACL, click Apply, then delete the ACL')
        self.acl.be.button(ui_name=self.acl.el['button def_add_acl']).click(1)
        self.acl.be.inputbox(ui_name=self.acl.el['inputbox acl_name'], ignore_hidden=True).set(name)
        self.acl.be.button(ui_name=self.acl.el['button add']).click(1)
        self.acl.be.button(ui_name=self.acl.el['button def_add_entry']).click()
        self.acl.be.button(ui_name=self.acl.el['button def_apply']).click()
        self.acl.waitWaitingDialogInvisiable()
        self.acl.be.button(ui_name=self.acl.el['button def_del_acl']).click(1)
        self.acl.be.button(ui_name=self.acl.el['button del'], section=self.acl.be.icon(attr=self.acl.el["icon del_dialog"], ignore_hidden=True).loc).click(1)
        
        self.step.genStep('The ACL name is not in the list and the Cancel button is enabled.')
        assert_true(name not in self.acl.be.select(comment='ACL Name').options)
        assert_true(self.acl.be.icon(attr=self.acl.el['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel')
        self.acl.be.icon(attr=self.acl.el['icon cancel']).click(1)
        
        self.step.genStep('The ACL name is in the list and Cancel button is disabled.')
        assert_true(name in self.acl.be.select(comment='ACL Name').options)
        assert_false(self.acl.be.icon(attr=self.acl.el['icon cancel']).is_enabled())
        
        self.step.genStep('Rename the ACL')
        self.acl.be.button(ui_name=self.acl.el['button def_rename_acl']).click(1)
        self.acl.be.inputbox(ui_name=self.acl.el['inputbox acl_name'], ignore_hidden=True).set(new_name)
        self.acl.be.button(ui_name=self.acl.el['button rename']).click(1)
        
        self.step.genStep('The new name is in the list and Cancel button is enabled.')
        assert_true(new_name in self.acl.be.select(comment='ACL Name').options)
        assert_true(self.acl.be.icon(attr=self.acl.el['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel')
        self.acl.be.icon(attr=self.acl.el['icon cancel']).click(1)
        
        self.step.genStep("The old name is in the list and the new name isn't. Cancel button is disabled.")
        assert_true(name in self.acl.be.select(comment='ACL Name').options)
        assert_true(new_name not in self.acl.be.select(comment='ACL Name').options)
        assert_false(self.acl.be.icon(attr=self.acl.el['icon cancel']).is_enabled())
        
        self.step.genStep('Add some rules in the ACL')
        orig_rules = self.acl.tb.data()
        self.acl.be.button(ui_name=self.acl.el['button def_add_entry']).click()
        
        self.step.genStep('The rules are displayed in the table.')
        assert_false(assertRecordsEqual(orig_rules,self.acl.tb.data()))
        assert_true(self.acl.be.icon(attr=self.acl.el['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel')
        self.acl.be.icon(attr=self.acl.el['icon cancel']).click(1)
        
        self.step.genStep('The rules just added are not in the table.')
        assert_true(assertRecordsEqual(orig_rules,self.acl.tb.data()))
        assert_false(self.acl.be.icon(attr=self.acl.el['icon cancel']).is_enabled())
        
        self.step.genStep('Add some rules in the ACL, click Apply, then delete a few rules just added.')
        self.acl.be.button(ui_name=self.acl.el['button def_add_entry']).click()
        self.acl.be.button(ui_name=self.acl.el['button def_apply']).click()
        self.acl.waitWaitingDialogInvisiable()
        orig_rules = self.acl.tb.data()
        self.acl.tb.delete()
        
        self.step.genStep('The deleted rules are not in the table.')
        assert_false(assertRecordsEqual(orig_rules,self.acl.tb.data()))
        assert_true(self.acl.be.icon(attr=self.acl.el['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel')
        self.acl.be.icon(attr=self.acl.el['icon cancel']).click(1)
        
        self.step.genStep('The rules deleted are displayed in the table again and Cancel button is disabled.')
        assert_true(assertRecordsEqual(orig_rules,self.acl.tb.data()))
        assert_false(self.acl.be.icon(attr=self.acl.el['icon cancel']).is_enabled())
        
    def tearDown(self):
        try:
            self.acl.delAllACLs()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
