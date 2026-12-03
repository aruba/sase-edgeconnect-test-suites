import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_mc_window_save_cancel_close
]
class TestSecuritypoliciesMcWindowSaveCancelClose(VxoaPolicyMcWindowSaveCancelCloseTemp, unittest.TestCase):
    """
    VXOA-45024: [VXOA-Configuration-Security Policies] Verify save, cancel and close buttons works well in window "Match Criteria"
    author: jlin
    """

    def init(self):
        self.page = ConfSecurityPolicies()
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))

    def before(self):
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
        self.step.genStep('Click Table View tab.')
        self.page.be.button(ui_name=self.els["button def_table_view"]).click()
        self.step.genStep("Add a rule.")
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button def_add_entry']).click(1)


    def test_securitypolicies_mc_window_save_cancel_close(self):
        self.vxoaPolicyMcWindowSaveCancelCloseTemp()
