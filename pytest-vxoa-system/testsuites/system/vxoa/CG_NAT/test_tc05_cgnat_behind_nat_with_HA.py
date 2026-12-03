import lab_credentials
import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_cgnat,
    pytest.mark.test_tc05_cgnat_behind_nat_with_HA
]
class TestCGNATBehindNATWithHA(SystemVxoaCGNATTemp, TestCase):
    """
    VXOA-61588: Testcase to Verify Edge-HA deployment with behind NAT flag enabled.
                Verify no duplicate IP alarm is thrown
    features: CGNAT
    author: rbaranwal
    Steps:
    1.Update wan label for HA peer appliance as MPLS2
    2. Configure HA
    3. Enable behind NAT for appliance wan interfaces(with overlay applied in setup).
    4. Verify Tunnels are up
    5. Verify no duplicate ip alarm is seen
    """

    def test_tc05_cgnat_behind_nat_with_HA(self):
        self.update_deployment_profile(sp=self.sps[2], all_update=False, label_update=True,
                                       interfaces=[self.dep_interfaces[0]],
                                       labels=[self.drive_data['all_wan_labels'][1]])

        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[1],
                           {"overlaySettings": {"ipsecUdpPort": str(int(self.ipsec_udp_port)+10)}})
        self.step.genStep("Configuring HA group for appliances %s %s" % (self.HA_appliances[0], self.HA_appliances[1]))
        self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1],
                           haint1=self.HA_interfaces[0], haint2=self.HA_interfaces[1], hasubnet=(lab_credentials.get('ip_2853') + "/24"),
                           mask=30, vlanstart=100, app1_lan_ha_ips=[], app1_wan_ha_ips=[], app1_wan_ha_nexthops=[],
                           app2_lan_ha_ips=[], app2_wan_ha_ips=[], app2_wan_ha_nexthops=[])

        self.update_deployment_profile(sp=self.sps[1], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])

        assert_true(self.verifyTunnels())
        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")

        self.update_deployment_profile(sp=self.sps[3], all_update=False, ip_update=True, ips=[self.wan1_ip],
                                       interfaces=[self.dep_interfaces[0]])
        time.sleep(120)

        assert_true(self.verifyTunnels())
        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")

    def tearDown(self):
        self.deleteHAgroup()
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[1],
                           {"overlaySettings": {"ipsecUdpPort": self.ipsec_udp_port}})
        self.update_deployment_profile(sp=self.sps[1], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       label_update=True, labels=[self.drive_data['all_wan_labels'][0]],
                                       nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       ip_update=True, ips=[self.wan2_ip], nat_update=True, nat_configs=[None])
