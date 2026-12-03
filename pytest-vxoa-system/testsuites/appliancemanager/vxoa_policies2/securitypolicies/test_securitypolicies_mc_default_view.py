import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.routepolicy,
    pytest.mark.test_securitypolicies_mc_default_view
]
class TestSecuritypoliciesMcDefaultView(VxoaPolicyMcDefViewTemp, unittest.TestCase):
    """
    VXOA-45038: [VXOA-Configuration-Security Policies] Verify the default view of Match Criteria window
    author: jlin
    """

    def init(self):
        self.page = ConfSecurityPolicies()
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))

    def before(self):
        self.step.genStep('Click Table View tab.')
        self.page.be.button(ui_name=self.els["button def_table_view"]).click()

        self.page.tb.delete()

        self.step.genStep("Add a new rule")
        self.page.be.button(ui_name=self.els['button add_rule']).click()

    def test_securitypolicies_mc_default_view(self):
        self.vxoaPolicyMcDefViewTemp()

