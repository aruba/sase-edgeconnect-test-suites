import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_cgnat,
    pytest.mark.test_tc15_cgnat_behind_nat_with_HA_diff_UDP_ports,
    pytest.mark.skip()
]
class TestCGNATBehindNATWithHADiffUDPPorts(SystemVxoaCGNATTemp, TestCase):
    """
    VXOA-xxxxx: Testcase to Verify Edge-HA deployment with behind NAT flag enabled. Verify no duplicate IP alarm is thrown
    features: CGNAT
    author: rbaranwal
    """

    def test_tc15_cgnat_behind_nat_with_HA_diff_UDP_ports(self):
        self.step.genStep("Configuring HA group for appliances %s %s" % (self.HA_appliances[0], self.HA_appliances[1]))
        self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1],
                           haint1=self.HA_interfaces[0],
                           haint2=self.HA_interfaces[1], hasubnet=(lab_credentials.get('ip_2853') + "/24"), mask=30, vlanstart=100, app1_lan_ha_ips=[], app1_wan_ha_ips=[], app1_wan_ha_nexthops=[], app2_lan_ha_ips=[], app2_wan_ha_ips=[], app2_wan_ha_nexthops=[])


        self.update_deployment_profile(sp=self.sps[2], all_update=False, ip_update=True, interfaces=['wan0'],
                                       ips=[self.wan0_ip], nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, ip_update=True, interfaces=['wan0'],
                                      ips=[self.wan0_ip], nat_update=True, nat_configs=["auto"])

        # Change the default ipsec ports
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[1], {"overlaySettings": {"ipsecUdpPort": "10003"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[2], {"overlaySettings": {"ipsecUdpPort": "10004"}})


        time.sleep(120)
        assert_true(self.verifyTunnels())
        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")

    def tearDown(self):
        self.deleteHAgroup()
        self.update_deployment_profile(sp=self.sps[2], all_update=False, ip_update=True, interfaces=['wan0'],
                                       ips=[self.wan1_ip], nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, ip_update=True, interfaces=['wan0'],
                                       ips=[self.wan2_ip], nat_update=True, nat_configs=[None])
