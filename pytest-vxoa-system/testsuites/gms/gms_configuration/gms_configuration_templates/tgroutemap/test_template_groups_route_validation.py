import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgroutemap,
    pytest.mark.test_template_groups_route_validation
]
class TestTemplateGroupsRouteValidation(TgRuleValidationTemp, unittest.TestCase):
    """
    Verify Priority, Source, Destination and Port Validations -- Route Map
    author: bdong
    """
    def init(self):
        self.els = dict(list(self.page.be.el["gms_templates"].items()) + list(self.page.be.el["gms_templates_route_policies"].items()) + list(self.page.be.el["gms_main_menu"].items()))
        self.temp = self.els['link tn_route_policies']
        self.pri_min = 1000
        self.pri_max = 9999
        
    def test_tgRouteRuleValidation(self):
        self.tgRuleValidationTemp()
