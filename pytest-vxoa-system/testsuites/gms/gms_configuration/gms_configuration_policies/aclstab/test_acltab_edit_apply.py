import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.aclstab,
    pytest.mark.test_acltab_edit_apply
]
class TestAclTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in ACL tab works well.
    author: llei
    """
    def init(self):
        self.report = ACLSTab()
        self.report.vel = dict(list(self.report.be.el['vxoa_conf_acl'].items()) + list(self.report.be.el['vxoa_conf_policy'].items()))

    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add_acl'], section=self.edit_section).click(1)
        self.map_name = genRandomChar('alphabet', 8)
        self.report.be.inputbox(ui_name=self.report.vel['inputbox acl_name'], ignore_hidden=True).set(self.map_name)
        self.report.be.button(ui_name=self.report.vel['button add']).click(1)
        self.report.be.button(ui_name=self.report.vel['button def_add_entry']).click()
        self.conf_settings = [self.app_name, self.map_name, '10', 'Match Everything', 'permit', '']

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        options = self.report.be.select(comment='ACLs', section=self.report.be.icon(attr=self.report.vel['icon hdr_ctn']).loc).options
        for i in range(len(options)):
            self.report.be.button(ui_name=self.report.vel['button def_del_acl']).click(1)
            self.report.be.button(ui_name=self.report.vel['button del'], section=self.report.be.icon(attr=self.report.vel['icon del_dialog'], ignore_hidden=True).loc).click(1)
        self.report.be.button(ui_name=self.report.vel['button def_apply']).click()
        self.report.waitWaitingDialogInvisiable()
        
    def test_aclTabEditApply(self):
        self.gmsEditApplyTemp()
