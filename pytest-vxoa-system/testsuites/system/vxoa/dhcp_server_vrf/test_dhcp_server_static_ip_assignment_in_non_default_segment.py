import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_server_vrf_temp import SystemVxoaDhcpServerVrfTemp
import copy
import re
from randmac import RandMac

pytestmark = [
    pytest.mark.dhcp_server_vrf,
    pytest.mark.test_dhcp_server_static_ip_assignment_for_non_default_segment
]
class TestDhcpServerStaticIpAssignmentForNonDefaultSegment(SystemVxoaDhcpServerVrfTemp, DhcpHelpers, TestCase):
    """
    verify dhcp server "static IP assignments" in segments "non-default"
    Verify dhcp server disabled in "default" segment, but enabled in "non-default" segment

    author: sselvarajan
    """
    def init(self):
        self.dut = self.sps[0]
        self.interfaces = ["lan0", "lan1"]
        self.tg_interfaces = ["eth1", "eth2"]
        self.redSeg_id = self.get_segment_id(segment=self.segments[0])
        self.defSeg_id = self.get_segment_id(segment="Default")
        base_dep_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut)
        self.base_dep_data = copy.deepcopy(base_dep_data)
        self.host = ["user1"]
        self.staticIp = [self.sp0_lan1_ip.replace("."+re.split("\.", self.sp0_lan1_ip)[3], "."+str(self.rangeEnd+5))]
        mac = RandMac("c2:01:00:00:00:00", True)
        self.staticMac = [str(mac)]
        self.clientmac = RandMac("d2:a1:00:00:00:00", True)

    def test_dhcp_server_static_ip_assignment_for_non_default_segment(self):
        """
        Test Steps:
            1)Configure lan0 as default segment, lan1 as non-default segment.
            2)Configure DHCP server with static IP assignment for non-default segment
            3)Verify DHCP server process in the appliance.
            4)Verify from TG using dhtest that the appliance serves IP for both static and non-static clients.
        """
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))
        self.Update_vrf_deployment(self.sps[0], self.interfaces[1], self.redSeg_id)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.laninterfaceNo[1], gw=self.sp0_lan1_ip,
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease, static_ip=True,
                             appliance_post=False, nepk=self.nepk_list[0])
        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        response = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan1" in response)
        self.verify_dhcp_assignment(tg=self.dhcp_client, mac=self.staticMac[0],
                                    interface=self.tg_interfaces[1], server_ip=self.sp0_lan1_ip,
                                    expected_ip=self.staticIp[0], host_name=self.host[0])
        self.step.genStep("Verify DHCP from non-static client")
        self.verify_dhcp_assignment(tg=self.dhcp_client, mac=self.clientmac,
                                    interface=self.tg_interfaces[1], server_ip=self.sp0_lan1_ip)

    def tearDown(self):
        self.step.genStep("Testcase tearDown started")
        self.step.genInfo(self.orig_deploymentjson)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[0], self.orig_deploymentjson)
