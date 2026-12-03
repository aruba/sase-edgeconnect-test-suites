import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_fw_zone_dependency
]
class TestSecuritypoliciesFwZoneDependency(unittest.TestCase):
    """
    VXOA-45443: [VXOA-Configuration-Security Policies] Verify the security policies are removed after the firewall zones are deleted
    author: jlin
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfSecurityPolicies()
        self.common_el = self.page.be.el['common_element']

    def test_securitypolicies_fw_zone_dependency(self):
        self.step.genStep("Add two firewall zones by rest API and wait 1 min.")
        self.page.addFirewallZoneByRest(count=2)
        time.sleep(60)
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click(5)

        self.step.genStep("Delete all security policies.")
        self.page.be.button(ui_name=self.page.el["button def_table_view"]).click()
        self.page.tb.delete()
        self.grid_sec = self.page.be.icon(attr=self.page.el['icon grid_view_container']).xpath
        self.page.be.button(ui_name=self.page.el["button def_apply"], section=self.grid_sec).click(2)

        self.step.genStep("Verify the table data is empty.")
        assert_true(len(self.page.tb.data()) == 0)

        self.step.genStep("Add two security polices which use the new firewall zones for From Zone and To Zone")
        for i in range(2):
            self.step.genInfo("Add the %s rule." % 'first' if i==0 else 'second')
            self.page.be.button(ui_name=self.page.el["button def_add_rule"]).click()
            zones = self.page.tb.select(row=i, column=self.page.el["table def_from_zone"], click=1)['loc'].text.split('\n')[1:]
            from_zone = zones[i]
            to_zone = zones[i + 1] if i == 0 else zones[i - 1]
            priority = random.randint(1, 65534)
            self.page.tb.set(row=i+1, value={self.page.el["table def_from_zone"]: from_zone})
            self.page.tb.set(row=i+1, value={self.page.el["table def_to_zone"]: to_zone})
            self.page.tb.set(row=i+1, value={self.page.el["table def_priority"]: priority})
        self.page.be.button(ui_name=self.page.el["button def_apply"], section=self.grid_sec).click(5)

        self.step.genStep("Verify the table data is not empty.")
        assert_true(len(self.page.tb.data()) > 0)

        self.step.genStep("Delete all firewall zones by rest API and wait for 3 minutes.")
        self.page.delAllZones()

        self.step.genStep("Refresh the Security Polices page and verify the new security policies is removed.")
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click(5)
        assert_true(len(self.page.tb.data()) == 0)

    def tearDown(self):
        try:
            self.page.delAllZones()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
