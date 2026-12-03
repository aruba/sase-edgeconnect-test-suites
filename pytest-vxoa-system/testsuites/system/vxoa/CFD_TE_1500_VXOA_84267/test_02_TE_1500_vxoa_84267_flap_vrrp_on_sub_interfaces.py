import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
import copy
from randmac import RandMac
import ipaddress
# import re

pytestmark = [
    pytest.mark.dhcp_cfd_TE1500,
    pytest.mark.test_02_TE1500_vxoa_84267_flap_vrrp_on_sub_interfaces
]

class TestTE1500Vxoa84267FlapVrrpOnSubInterfaces(SystemVxoaDhcpFailoverTemp, DhcpHelpers, TestCase):
    """
    Description: Flap VRRP interface(Sub-interfaces -lan0.11,lan0.12, ..) and verify DHCP relay functionality
    author: sselvarajan
    Category/group: DHCP
    CFD: TE-1500 /VXOA-84267
    SPATMN-7898

    Supported version: 9.4.6 and above

    Test Steps:
    Sub-interface configuration, VRRP and DHCP relay setup done in test_00_TE_1500_vxoa_84267_setup.py

    1)DHCP server running on TGb behind the appliance ECVC.
    2)DHCP relay configured on sub-interfaces of lan0 with VRRP enabled on lan0 interface of ECVA.
    3)Ensure ECVA is master for lan0 VRRP.
    4)Verify DHCP relay for all sub-interfaces are working fine when ECVA is master.
    5)Bringdown lan0.11 & lan0.18 interfaces of ECVA(appliance) and ensure ECVC becomes master.
    6)Verify DHCP relay for all sub-interfaces are working fine when ECVC is master for lan0.11 & lan0.18.
    7)Bringup the sub-interfaces interface of ECVA.
    """
    def init(self):
        self.tg_names = self.get_tgs(self.tb_components)

    def test_02_TE_1500_vxoa_84267_flap_vrrp_on_sub_interfaces(self):
        self.dhcp_server = self.tgs[1]
        self.dhcp_client = self.tgs[0]
        self.sub_interfaces = list(self.relay_dep_data.keys())
        self.intf_list = [self.sub_interfaces[0], self.sub_interfaces[-1]]
        intf_data = self.dhcp_server['tgsess'].execute("ip addr show eth1")
        pattern = "inet (\d+\.\d+\.\d+\.\d+\/\d.)"
        self.dhcp_server_ip =  re.search(pattern, intf_data).group(1)
        self.step.genInfo("Bring down {} interfaces appliance {}. ".format(self.intf_list, self.sps[0]['name']))
        for interface in self.intf_list:
            self.spsessions[0].execute("interface {} shutdown".format(interface))
        time.sleep(10)
        self.step.genInfo("Verify {} VRRP state is master for {} interfaces.".format(self.sps[1]['name'], self.intf_list))
        for interface in self.sub_interfaces:
            if interface in self.intf_list:
                self.verify_vrrp_state(self.spsessions[1], interface, "master")
            else:
                self.verify_vrrp_state(self.spsessions[0], interface, "master")
        self.step.genStep("Verify DHCP relay when {} is master for {} interfaces.".format(self.sps[1]['name'], self.intf_list))
        for interface in self.sub_interfaces:
            if interface in self.intf_list:
                relay_ip = self.getIntfIP(sess=self.spsessions[1], intf=interface, cli_type='spcli')
                self.verify_dhcp_assignment(tg=self.dhcp_client, mac=str(RandMac("51:1a:1b:00:00:00", True)), interface=interface.replace("lan0.", "eth1."),
                                            server_ip=self.dhcp_server_ip.split('/')[0])
                self.verifyFlowDhcp(relay_ip, self.dhcp_server_ip.split('/')[0], port1=67, port2=67, sp=self.sps[1], appExp='Bootp-dhcp')
            else:
                relay_ip = self.getIntfIP(sess=self.spsessions[0], intf=interface, cli_type='spcli')
                self.verify_dhcp_assignment(tg=self.dhcp_client, mac=str(RandMac("61:1a:1b:00:00:00", True)), interface=interface.replace("lan0.", "eth1."),
                                            server_ip=self.dhcp_server_ip.split('/')[0])
                self.verifyFlowDhcp(relay_ip, self.dhcp_server_ip.split('/')[0], port1=67, port2=67, sp=self.sps[0], appExp='Bootp-dhcp')

    def tearDown(self):
         self.step.genInfo("test_02: Teardown- Bringing up {} interfaces on appliance {}. ".format(self.intf_list, self.sps[0]['name']))
         for interface in self.intf_list:
            self.spsessions[0].execute("no interface {} shutdown".format(interface))
         time.sleep(10)
         for interface in self.intf_list:
                self.verify_vrrp_state(self.spsessions[0], interface, "master")
