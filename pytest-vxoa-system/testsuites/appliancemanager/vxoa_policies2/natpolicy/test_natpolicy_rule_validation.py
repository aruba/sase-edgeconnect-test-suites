import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_rule_validation
]
class TestNatPolicyRuleValidation(VxoaPolicyRuleValidationTemp, unittest.TestCase):
    """
    sel-765:Validations for map name, "Priority", "Source IP/subnet", "Dest IP/subnet", "Source:Dest Po" fields.
    author: bdong
    """
    def init(self):
        self.page = Nat()

    def before(self):
        self.step.genStep('Click icon of "Advanced Setings".')
        ctn_sec = self.page.be.icon(attr=self.page.el['icon ctn_sec']).xpath
        self.page.be.icon(attr=self.page.el['icon adv_btn'], section=ctn_sec).click(1)
        
    def test_natpolicy_rule_validation(self):
        self.vxoaPolicyRuleValidationTemp()

    def after(self):
        self.step.genStep('Set "Priority" to number which is in range 40000~50000, and apply.')
        self.page.be.button(ui_name=self.page.el['button def_add_entry']).click(1)
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        pri = str(random.randint(40000,50000))
        self.page.tb.set(value={self.els['table cmn_pri']:pri})
        self.step.genStep('Verify error message is poped to show that priorify "40000~50000" can not be used.')
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.els['text invalid_priority_dyn'])
