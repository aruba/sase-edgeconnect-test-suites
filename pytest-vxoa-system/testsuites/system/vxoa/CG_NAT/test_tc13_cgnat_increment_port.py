import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_cgnat,
    pytest.mark.test_tc13_cgnat_increment_port
]
class TestCGNATIncrementPort(SystemVxoaCGNATTemp, TestCase):
    """
    VXOA-61594: Testcase to Verify down. Verify In HA/Same site setup,
    change the default port range on Orchestrator -> Orchestration Settings -> Increment port by
    and verify that all tunnels come up after going  no duplicate IP alarm is thrown
    features: CGNAT
    author: rbaranwal
        Steps:
    1. From overlay manager settings, increment ipsec udp port by 5
    2. Enable behind NAT for appliance wan interfaces(with overlay applied in setup).
    2. Verify Tunnels are up
    3. Verify no duplicate ip alarm is seen
    """

    def test_tc13_cgnat_increment_port(self):
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data['ipsecUdpPortIncrement'] = manager_data['ipsecUdpPortIncrement'] + 5
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
        self.update_deployment_profile(sp=self.sps[1], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])
        self.removeBIO()
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO()
        time.sleep(120)
        assert_true(self.verifyTunnels())
        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")

    def tearDown(self):
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data['ipsecUdpPortIncrement'] = manager_data['ipsecUdpPortIncrement'] - 5
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
        self.update_deployment_profile(sp=self.sps[1], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
