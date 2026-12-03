import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_mc_window_save_cancel_close
]
class TestNATPolicyMcWindowSaveCancelClose(VxoaPolicyMcWindowSaveCancelCloseTemp, unittest.TestCase):
    """
    sel-1263:Verify buttons save, cancle and close work well in window "Match Criteria".
    author: yizhang
    """
    def init(self):
        self.page = Nat()
    
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        self.step.genStep('Add ACLs.')
        self.acl = Acl()
        self.acl_names = []
        for i in range(5):
            self.acl_name = genRandomChar('alphabet', 8)
            self.acl.be.button(ui_name=self.acl.el['button def_add_acl']).click(1)
            self.acl.be.inputbox(ui_name=self.acl.el['inputbox acl_name'], ignore_hidden=True).set(self.acl_name)
            self.acl.be.button(ui_name=self.acl.el['button add']).click(1)
            self.step.genStep('Click button "Add Rule" to add a new rule.')
            self.acl.be.button(ui_name=self.els['button add_rule']).click()
            self.acl_names.append(self.acl_name)
        self.acl.be.button(ui_name=self.els['button apply']).click()
        self.acl.waitWaitingDialogInvisiable()
        self.page.menu.select()
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep('Click icon of "Advanced Settings".')
        ctn_sec = self.page.be.icon(attr=self.els['icon ctn_sec']).xpath
        self.page.be.icon(attr=self.els['icon adv_btn'], section=ctn_sec).click(1)
        
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button add_rule']).click()
    
    def test_natpolicy_mc_window_save_cancel_close(self):
        self.vxoaPolicyMcWindowSaveCancelCloseTemp()
