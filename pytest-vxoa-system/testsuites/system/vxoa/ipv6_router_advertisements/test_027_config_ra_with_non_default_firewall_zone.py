import pytest
import time
from tabnanny import verbose

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from conftest import assert_equal


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_027_config_ra_with_non_default_firewall_zone
]
class Test027ConfigRaWithNonDefaultFirewallZone(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78647: Configure IPv6 RA with non-default Firewall Zone.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Create non default firewall zone (Test1).
        2. Update non default firewall zone fon lan0.
        3. Configure RA on IPv6 configured lan interface (lan0).
        4. Verify that RA process started and Appliance sending RA Message to Host.
        5. Verify radvd conf file.
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]
        self.zones = ['test1']

    def test_027_config_ra_with_non_default_firewall_zone(self):
        self.step.genStep("Adding non default firewall zone %s." % self.zones[0])
        self.add_zones(self.zones)
        zone_id = int(self.get_zone_id_from_sp(self.spb, self.zones[0]))
        dep_data = copy.deepcopy(self.spb_init_org_deployment)
        self.step.genStep("Update non default firewall zone %s on lan0." % self.zones[0])
        for mode_if in dep_data.get("modeIfs", []):
            if mode_if.get("ifName") == self.ra_intf1:
                for appliance_ip in mode_if.get("applianceIPs", []):
                    appliance_ip["zone"] = zone_id
                    break
                break
        self.step.genInfo("Deployment data is: %s" % dep_data)
        appliancePostBySp(RestURL.DEPLOYMENT, dep_data, self.spb)
        time.sleep(30)
        self.SystemVxoaIPv6RaTemp()

    def cleanup(self):
        try:
            self.delete_zones()
            self.restore_deployment_using_rest(self.spb, self.spb_init_org_deployment)
            time.sleep(30)
            self.remove_tg_ip_based_on_ra_prefix(self.tgs[0], self.exp_prefixes)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



