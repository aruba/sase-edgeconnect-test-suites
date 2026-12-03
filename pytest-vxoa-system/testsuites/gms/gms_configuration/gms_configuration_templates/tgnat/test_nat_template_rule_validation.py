import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgnat,
    pytest.mark.test_TgNatRuleValidation
]
class TestTgNatRuleValidation(TgRuleValidationTemp, unittest.TestCase):
    """
    Validations for map name, "Priority", "Source IP/subnet", "Dest IP/subnet", "Source:Dest Po" fields.
    author: bdong
    """
    def init(self):
        self.els = dict(list(self.page.be.el["gms_templates"].items()) + list(self.page.be.el["gms_templates_nat"].items()) + list(self.page.be.el["gms_main_menu"].items()))
        self.temp = self.els['link tn_nat']
        self.page.tb(index=self.els['table hdr_pri'])
        self.pri_min = 1000
        self.pri_max = 9999

    def before(self):
        self.step.genStep('Click icon of "Advanced Setings".')
        ctn_sec = self.page.be.icon(attr=self.els['icon ctn_sec']).xpath
        self.page.be.icon(attr=self.els['icon adv_btn'], section=ctn_sec).click(1)
        self.page.tb.delete()
        
    def test_tgNatRuleValidation(self):
        self.tgRuleValidationTemp()
