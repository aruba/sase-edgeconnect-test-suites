import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_mini,
    pytest.mark.test_zbf_intra_zone_deny_allow
]
class TestZbfIntraZoneDenyAllow(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44754: Add security map for intra zone and verify traffic could be allowed or denied correctly
    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG4']
        self.ports += list(self.drive_data['ports_business'])
        self.intra = "Intra"
        self.security_priority = '10'
        zones_rest = getGmsRestSession(GmsRestURL.ZONES)
        self.intra_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.intra})])
        self.security_map = '%s to %s (%s_%s)' % (self.zones[self.zones.index(self.intra)], self.zones[self.zones.index(self.intra)], self.intra_zoneid, self.intra_zoneid)
        self.security_action = 'Deny'
        self.security_reason = 'Policy'

    def test_zbf_intra_zone_deny_allow(self):
        self.step.genStep("Positive test: test flows match the allow criteria, verify the flows are allowed.")
        self.systemVxoaZoneBasedFirewallIntraZoneTemp()

        self.step.genStep("Negative test: test flows not match the allow criteria, verify the flows are denied.")
        self.ports = self.drive_data['ports_for_negative']
        self.security_priority = 'default'
        self.security_action = 'Allow'
        self.systemVxoaZoneBasedFirewallIntraZoneTemp()
