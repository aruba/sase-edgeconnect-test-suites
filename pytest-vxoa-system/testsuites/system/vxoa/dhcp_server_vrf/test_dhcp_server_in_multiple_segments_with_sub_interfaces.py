import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_server_vrf_temp import SystemVxoaDhcpServerVrfTemp
import copy
import time
from randmac import RandMac


pytestmark = [
    pytest.mark.dhcp_server_vrf,
    pytest.mark.test_dhcp_server_in_multiple_segments_with_sub_interfaces
]
class TestDhcpServerinMultipleSegmentsWithSubInterfaces(SystemVxoaDhcpServerVrfTemp, DhcpHelpers, TestCase):
    """
    Verify DHCP server in multiple segments (default:lan0, red:lan0.100, green:lan0.101, yellow:lan0.102)
    
    author: sselvarajan
    """
    def init(self):
        """

        """
        self.dut = self.sps[0]
        self.interface = "lan0"
        self.tg_interface = "eth1"
        self.seg_id = []
        for segment in self.segments:
            self.seg_id.append(self.get_segment_id(segment=segment))
        base_dep_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut)
        self.base_dep_data = copy.deepcopy(base_dep_data)

    def test_dhcp_server_in_multiple_segments_with_sub_interfaces(self):
        """
        Test Steps:
            1) Configure Sub interfaces in lan0.
            2) Configure vlan interfaces in the TG for the same vlan's
            3) Assign non_default segments to the sub interfaces and configure DHCP server on each sub interfaces.
            4) Verify the dhcp client from the TG for all the segments using dhtest.
        """
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.laninterfaceNo[0], gw=self.sp0_lan0_ip,
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease, appliance_post=False,
                             nepk=self.nepk_list[0])
        sub_interfaces, vlans = self.configure_sub_interface(self.nepk_list[0],
                                                             self.interface, self.sp0_lan0_ip, 3, 100, dhcp=True)
        for seg, vlan in zip(self.seg_id, vlans):
            self.Update_vrf_deployment(self.sps[0], self.interface, seg, sub_interface=True, vlan=vlan)
        lan0_100 = self.getIntfIP(sess=self.spsessions[0], intf="lan0.100", cli_type='spcli')
        lan0_101 = self.getIntfIP(sess=self.spsessions[0], intf="lan0.101", cli_type='spcli')
        lan0_102 = self.getIntfIP(sess=self.spsessions[0], intf="lan0.102", cli_type='spcli')
        time.sleep(10)
        self.step.genStep("Verify that DHCP Server process is started")
        self.ConfigVlanOnTG(self.tg_ses[0], "eth1", 3, 100)
        applianceCliToShell(self.spsessions[0])
        response = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0 lan0.100 lan0.101 lan0.102"
                    in response)
        self.verify_dhcp_assignment(tg=self.dhcp_client, mac=str(RandMac("a1:aa:df:00:00:00", False)),
                                    interface=self.tg_interface, server_ip=self.sp0_lan0_ip)
        self.verify_dhcp_assignment(tg=self.dhcp_client, mac=str(RandMac("b1:bb:00:00:00:00", False)),
                                    interface=self.tg_interface+".100", server_ip=lan0_100)
        self.verify_dhcp_assignment(tg=self.dhcp_client, mac=str(RandMac("c1:cc:00:00:00:00", False)),
                                    interface=self.tg_interface + ".101", server_ip=lan0_101)
        self.verify_dhcp_assignment(tg=self.dhcp_client, mac=str(RandMac("d1:dd:00:00:00:00", False)),
                                    interface=self.tg_interface + ".102", server_ip=lan0_102)
    def tearDown(self):
        self.step.genStep("Testcase tearDown started")
        self.remove_vlan_in_tg(self.tg_ses[0], "eth1", 3, 100)
        self.step.genInfo(self.orig_deploymentjson)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[0], self.orig_deploymentjson)
