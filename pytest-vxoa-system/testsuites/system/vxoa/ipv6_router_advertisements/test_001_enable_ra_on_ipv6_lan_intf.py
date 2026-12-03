import pytest
from tabnanny import verbose

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_001_enable_ra_on_ipv6_lan_intf
]
class Test001EnableRaOnIPv6LanIntf(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78621: Enabled RA on the IPv6 configured lan interface.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Enable RA on the IPv6 configured lan interface (lan0).
        2. Verify that RA process started and Appliance sending RA Message to Host.
    """

    def init(self):
        self.spb = self.sps[0]

    def test_001_enable_ra_on_ipv6_lan_intf(self):
        self.SystemVxoaIPv6RaTemp()

    def cleanup(self):
        try:
            self.restore_deployment_using_rest(self.spb, self.spb_init_org_deployment)
            time.sleep(30)
            self.remove_tg_ip_based_on_ra_prefix(self.tgs[0], self.exp_prefixes)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



