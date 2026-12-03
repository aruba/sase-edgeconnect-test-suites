import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_optimization_map,
    pytest.mark.test_template_groups_opt_validation
]
class TestTemplateGroupsOptValidation(TgRuleValidationTemp, unittest.TestCase):
    """
    Verify Priority, Source, Destination and Port Validations -- Optimization Map
    author: bdong
    """
    def init(self):
        self.els = dict(list(self.page.be.el["gms_templates"].items()) + list(self.page.be.el["gms_templates_opt_policies"].items()) + list(self.page.be.el["gms_main_menu"].items()))
        self.temp = self.els['link tn_opt_policies']
        self.pri_min = 1000
        self.pri_max = 9999
        self.els['text invalid_priority1'] = self.els['text invalid_priority1'] % (self.pri_min, self.pri_max)
        
    def test_tgOptRuleValidation(self):
        self.tgRuleValidationTemp()
