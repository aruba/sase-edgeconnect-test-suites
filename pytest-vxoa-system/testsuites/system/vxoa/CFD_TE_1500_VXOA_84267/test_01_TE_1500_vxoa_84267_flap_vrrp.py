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
    pytest.mark.test_01_TE1500_vxoa_84267_flap_vrrp
]

class TestTE1500Vxoa84267FlapVrrp(SystemVxoaDhcpFailoverTemp, DhcpHelpers, TestCase):
    """
    Description:Flap VRRP interface(main interface -lan0) and verify DHCP relay functionality
    author: sselvarajan
    Category/group: DHCP
    CFD: TE-1500 /VXOA-84267
    SPATMN-7897
    Supported version: 9.4.6 and above

    Test Steps:
    Sub-interface configuration, VRRP and DHCP relay setup done in test_00_TE_1500_vxoa_84267_setup.py

    1)DHCP server running on TGb behind the appliance ECVC.
    2)DHCP relay configured on sub-interfaces of lan0 with VRRP enabled on lan0 interface of ECVA.
    3)Ensure ECVA is master for lan0 VRRP.
    4)Verify DHCP relay for all sub-interfaces are working fine when ECVA is master.
    5)Bringdown lan0 interface of ECVA(appliance) and ensure ECVC becomes master for lan0 VRRP.
    6)Verify DHCP relay for all sub-interfaces are working fine when ECVC is master.
    7)Bringup lan0 interface of ECVA.
    """
    def init(self):
        self.tg_names = self.get_tgs(self.tb_components)
        self.client_mac = []
        for i in range(0, 8):
            self.client_mac.append(str(RandMac("81:1a:00:00:00:00", True)))
        # self.sp1_lan0_ip = self.getIntfIP(sess=self.spsessions[1], intf="lan0", cli_type='spcli')

    def test_01_TE_1500_vxoa_84267_flap_vrrp(self):
        self.dhcp_server = self.tgs[1]
        self.dhcp_client = self.tgs[0]
        intf_data = self.dhcp_server['tgsess'].execute("ip addr show eth1")
        pattern = "inet (\d+\.\d+\.\d+\.\d+\/\d.)"
        self.dhcp_server_ip =  re.search(pattern, intf_data).group(1)
        self.verify_vrrp_state(self.spsessions[0], "lan0", "master")
        for interface in list(self.relay_dep_data.keys()):
            relay_ip = self.getIntfIP(sess=self.spsessions[0], intf=interface, cli_type='spcli')
            self.verify_dhcp_assignment(tg=self.dhcp_client, mac=str(RandMac("81:1a:00:00:00:00", True)), interface=interface.replace("lan0.", "eth1."),
                                                      server_ip=self.dhcp_server_ip.split('/')[0])
            self.verifyFlowDhcp(relay_ip, self.dhcp_server_ip.split('/')[0], port1=67, port2=67, sp=self.sps[0], appExp='Bootp-dhcp')
        
        self.step.genInfo("Bringdown lan0 interface appliance {}. ".format(self.sps[0]['name']))
        self.spsessions[0].execute("interface lan0 shutdown")
        time.sleep(10)
        self.step.genInfo("Verify {} VRRP state is master after flapping lan0 interface.".format(self.sps[1]['name']))
        self.verify_vrrp_state(self.spsessions[1], "lan0", "master")
        self.step.genStep("Verify DHCP relay when {} is master.".format(self.sps[1]['name']))
        for interface in list(self.relay_dep_data.keys()):
            relay_ip = self.getIntfIP(sess=self.spsessions[1], intf=interface, cli_type='spcli')
            self.verify_dhcp_assignment(tg=self.dhcp_client, mac=str(RandMac("66:1a:00:00:00:00", True)), interface=interface.replace("lan0.", "eth1."),
                                                      server_ip=self.dhcp_server_ip.split('/')[0])
            self.verifyFlowDhcp(relay_ip, self.dhcp_server_ip.split('/')[0], port1=67, port2=67, sp=self.sps[1], appExp='Bootp-dhcp')

    def tearDown(self):
         self.step.genInfo("test_01: Teardown- Bringing up {} interfaces on appliance {}. ".format("lan0", self.sps[0]['name']))
         self.spsessions[0].execute("no interface lan0 shutdown")
         time.sleep(10)
         self.verify_vrrp_state(self.spsessions[0], "lan0", "master")
