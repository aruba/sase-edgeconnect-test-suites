import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.aclstab,
    pytest.mark.test_aclstab_edit_validation
]
class TestACLTabEditValidation(GmsEditPolicyValidationTemp, unittest.TestCase):
    """
    Validations for ACL tab Edit dialog
    author: yizhang
    """
    def init(self):
        self.report = ACLSTab()
        self.report.vel = dict(list(self.report.be.el['vxoa_conf_policy'].items()) + list(self.report.be.el['vxoa_conf_acl'].items()))
    
    def extra(self):
        self.step.genStep('Add an ACL')
        options = self.report.be.select(comment='ACLs', section=self.report.be.icon(attr=self.report.vel['icon hdr_ctn']).xpath).options
        for i in range(len(options)):
            self.report.be.button(ui_name=self.report.vel['button def_del_acl']).click(1)
            self.report.be.button(ui_name=self.report.vel['button del'], section=self.report.be.icon(attr=self.report.vel['icon del_dialog'], ignore_hidden=True).loc).click(1)
        self.report.be.button(ui_name=self.report.vel['button def_apply'], section=self.edit_section).click()
        self.report.waitWaitingDialogInvisiable()
        self.report.be.button(ui_name=self.report.vel['button def_add_acl']).click(1)
        self.report.be.inputbox(ui_name=self.report.vel['inputbox acl_name'], ignore_hidden=True).set(self.report.vel['text def_map_name'])
        self.report.be.button(ui_name=self.report.vel['button add']).click()
        self.report.vel['button add_map'] = self.report.vel['button def_add_acl']
        self.report.vel['button rename_map'] = self.report.vel['button def_rename_acl']
        self.report.vel['inputbox map_name'] = self.report.vel['inputbox acl_name']
    
    def test_ACLTabEditValidation(self):
        self.gmsEditPolicyValidationTemp()
