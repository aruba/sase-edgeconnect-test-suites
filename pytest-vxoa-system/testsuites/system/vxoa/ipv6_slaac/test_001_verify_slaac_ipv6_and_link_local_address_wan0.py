import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_slaac,
    pytest.mark.test_001_verify_slaac_ipv6_and_link_local_address_wan0
]
class Test001VerifySlaacIpv6AndLinkLocalAddressWan0(SystemVxoaIPv6SlaacTemp, TestCase):
    """
    VXOA-75079: Deployment with SLAAC: Verify IPv6 SLAAC address and link local address after configuring SLAAC on wan interface.

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Modify the Deployment page wan0 interface to get IPv6 SLAAC address.
        2. Verify interface SLAAC IPv6 and link local address on wan0 interface.
        3. Reboot the appliance.
        4. Verify interface SLAAC IPv6 and link local address on wan0 interface.
    """

    def init(self):
        self.wan_intf = self.dep_interfaces[0]      # wan0
        self.exp_ipv6_network = self.drive_data['ecva_wan0_slaac_network'][0]        # <redacted-ip>/64
        self.exp_ipv6_range = self.drive_data['ecva_wan0_slaac_range'][0]            # full
        self.label = self.drive_data['all_wan_labels'][0]                            # MPLS1

    def test_001_verify_slaac_ipv6_and_link_local_address_wan0(self):
        self.config_slaac_ip_on_wan_intf(self.sps[0], wan_intf=self.wan_intf, label=self.label)
        time.sleep(60)
        self.verify_ipv6_address(self.spsessions[0], ipv6_network=self.exp_ipv6_network, ipv6_range=self.exp_ipv6_range,
                                 wan_intf=self.wan_intf)
        self.verify_link_local_address(self.spsessions[0], wan_intf=self.wan_intf)
        self.spsessions[0].execute("reboot")
        time.sleep(180)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.verify_ipv6_address(self.spsessions[0], ipv6_network=self.exp_ipv6_network, ipv6_range=self.exp_ipv6_range,
                                 wan_intf=self.wan_intf)
        self.verify_link_local_address(self.spsessions[0], wan_intf=self.dep_interfaces[0])

    def tearDown(self):
        try:
            self.restore_deployment_using_rest(self.sps[0], self.spa_init_org_deployment)
            time.sleep(30)
            self.step.genInfo("Closing the SP sessions")
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



