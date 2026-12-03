import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_cgnat,
    pytest.mark.test_tc10_cgnat_update_appliance_port
]
class TestCGNATUpdateAppliancePort(SystemVxoaCGNATTemp, TestCase):
    """
    VXOA-61592: Testcase to Verify Change the default port on one of the appliances
                and verify new tunnels are build and no duplicate alarm is thrown
    features: CGNAT
    author: rbaranwal
    Steps:
    1. Enable behind NAT for appliance wan interfaces(with overlay applied in setup).
    2. Verify Tunnels are up
    3. Verify no duplicate ip alarm is seen
    4. Update tunnel UDP port on one appliance
    6. Verify Tunnels are up
    7. Verify no duplicate ip alarm is seen
    """

    def test_tc10_cgnat_update_appliance_port(self):
        self.update_deployment_profile(sp=self.sps[1], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[self.nat_ip])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[self.nat_ip])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[self.nat_ip])

        assert_true(self.verifyTunnels())
        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")

        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[1],
                           {"overlaySettings": {"ipsecUdpPort": str(int(self.ipsec_udp_port) + 10)}})
        time.sleep(60)
        assert_true(self.verifyTunnels())
        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")



    def tearDown(self):
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[1],
                           {"overlaySettings": {"ipsecUdpPort": self.ipsec_udp_port}})
        self.update_deployment_profile(sp=self.sps[1], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
