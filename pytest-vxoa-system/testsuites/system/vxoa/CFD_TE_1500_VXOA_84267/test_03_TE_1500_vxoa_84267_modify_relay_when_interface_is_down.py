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
    pytest.mark.test_03_TE1500_vxoa_84267_modify_relay_when_interface_is_down
]

class TestTE1500Vxoa84267ModifyRelayWhenInterfaceIsDown(SystemVxoaDhcpFailoverTemp, DhcpHelpers, TestCase):
    """
    Description: Modify DHCP relay when interface is down and verify DHCP relay functionality once the interface comes up.
    author: sselvarajan
    Category/group: DHCP
    CFD: TE-1500 /VXOA-84267
    SPATMN-7899
    Supported version: 9.4.6 and above

    Test Steps:
    Sub-interface configuration, VRRP and DHCP relay setup done in test_00_TE_1500_vxoa_84267_setup.py

    1)DHCP server running on TGb behind the appliance ECVC.
    2)DHCP relay configured on sub-interfaces of lan0 with VRRP enabled on lan0 interface of ECVA.
    3)Ensure ECVA is master for lan0 VRRP.
    4)Bringdown some subinterfaces of ECVA(appliance) and ensure ECVC becomes master.
    5)Modify DHCP relay parameters and apply the configuration.
    6)Bringup sub-interface of ECVA.
    7)Verify DHCP relay for all sub-interfaces are working fine when ECVC is master.
 
    """
    def init(self):
        self.tg_names = self.get_tgs(self.tb_components)

    def test_03_TE_1500_vxoa_84267_modify_relay_when_interface_is_down(self):
        self.dhcp_server = self.tgs[1]
        self.dhcp_client = self.tgs[0]
        self.sub_interfaces = list(self.relay_dep_data.keys())
        self.intf_list = [self.sub_interfaces[2], self.sub_interfaces[4]]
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
        self.step.genStep("Modify DHCP relay when {} interfaces are down on appliance {}.".format(self.intf_list, self.sps[0]['name']))
        for sp in self.sps:
            sp_json_data = applianceGetBySp(RestURL.DEPLOYMENT, sp)
            self.setupDHCPRelay(sp_json_data, interface=self.relay_dep_data, appliance=sp, subopt5=False)
        time.sleep(5)
        self.step.genInfo("Bring up {} interfaces appliance {}. ".format(self.intf_list, self.sps[0]['name']))
        for interface in self.intf_list:
            self.spsessions[0].execute("no interface {} shutdown".format(interface))
        time.sleep(10)
        self.step.genInfo("Verify {} VRRP state is master for {} interfaces.".format(self.sps[0]['name'], self.intf_list))
        for interface in self.sub_interfaces:
            if interface in self.intf_list:
                self.verify_vrrp_state(self.spsessions[0], interface, "master")
        self.step.genStep("Verify DHCP relay for all the interfaces after DHCP relay config modification and bringing up the interface ")
        for interface in list(self.relay_dep_data.keys()):
            relay_ip = self.getIntfIP(sess=self.spsessions[0], intf=interface, cli_type='spcli')
            self.verify_dhcp_assignment(tg=self.dhcp_client, mac=str(RandMac("88:4a:b0:00:00:00", True)), interface=interface.replace("lan0.", "eth1."),
                                                      server_ip=self.dhcp_server_ip.split('/')[0])
            self.verifyFlowDhcp(relay_ip, self.dhcp_server_ip.split('/')[0], port1=67, port2=67, sp=self.sps[0], appExp='Bootp-dhcp')
    
    def tearDown(self):
         self.step.genInfo("test_03: Teardown- Bringing up {} interfaces on appliance {}. ".format(self.intf_list, self.sps[0]['name']))
         for interface in self.intf_list:
            self.spsessions[0].execute("no interface {} shutdown".format(interface))
         time.sleep(10)
         for interface in self.intf_list:
                self.verify_vrrp_state(self.spsessions[0], interface, "master")
