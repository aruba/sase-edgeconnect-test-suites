import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_server_vrf_temp import SystemVxoaDhcpServerVrfTemp
import copy
import time
from randmac import RandMac
import threading

pytestmark = [
    pytest.mark.dhcp_server_vrf,
    pytest.mark.test_dhcp_server_in_multiple_non_default_segments
]
class TestDhcpServerinMultipleNonDefaultSegments(SystemVxoaDhcpServerVrfTemp, DhcpHelpers, TestCase):
    """
    Verify dhcp server in multiple "non-defaul" segments ("default" segment not configured)
    author: sselvarajan
    """
    def init(self):
        self.dut = self.sps[0]
        self.interfaces = ["lan0", "lan1"]
        self.tg_interfaces = ["eth1", "eth2"]
        self.redSeg_id = self.get_segment_id(segment=self.segments[0])
        self.greenSeg_id = self.get_segment_id(segment=self.segments[1])
        self.defSeg_id = self.get_segment_id(segment="Default")
        base_dep_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut)
        self.base_dep_data = copy.deepcopy(base_dep_data)
        self.client1_mac = RandMac("ef:01:00:00:00:00", True)
        self.client2_mac = RandMac("ac:02:00:00:00:00", True)

    def test_dhcp_server_in_multiple_non_default_segments(self):
        """
        Test Steps:
            1)Configure lan0 as non-default segment(red), lan1 as non-default segment(green).
            2)Configure DHCP server in both lan0, lan1 interfaces.
            3)Verify DHCP server process in the appliance.
            4)Verify from TG using dhtest that the appliance serves IP in both red and green segments.
        """
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))
        self.Update_vrf_deployment(self.sps[0], self.interfaces[0], self.redSeg_id)
        self.Update_vrf_deployment(self.sps[0], self.interfaces[1], self.greenSeg_id)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.laninterfaceNo[0], gw=self.sp0_lan0_ip,
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease, appliance_post=False,
                             nepk=self.nepk_list[0])
        time.sleep(15)
        new_json_data = applianceGet(RestURL.DEPLOYMENT)
        self.setupDHCPServer(json_data=new_json_data, interfaceNO=self.laninterfaceNo[1], gw=self.sp0_lan1_ip,
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease, appliance_post=False,
                             nepk=self.nepk_list[0])
        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        response = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0 lan1" in response)
        self.verify_dhcp_assignment(tg=self.dhcp_client, mac=self.client1_mac,
                                    interface=self.tg_interfaces[0], server_ip=self.sp0_lan0_ip)
        self.verify_dhcp_assignment(tg=self.dhcp_client, mac=self.client2_mac,
                                    interface=self.tg_interfaces[1], server_ip=self.sp0_lan1_ip)

    def tearDown(self):
        self.step.genStep("Testcase tearDown started")
        self.step.genInfo(self.orig_deploymentjson)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[0], self.orig_deploymentjson)




