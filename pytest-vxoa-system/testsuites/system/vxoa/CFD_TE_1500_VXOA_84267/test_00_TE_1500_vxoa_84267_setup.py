import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
import copy
from randmac import RandMac
import ipaddress
 
pytestmark = [
    pytest.mark.dhcp_cfd_TE1500,
    pytest.mark.test_00_TE1500_vxoa_84267_setup
]
class TestDhcpcfdTE1500Setup(SystemVxoaDhcpFailoverTemp, TestCase):
    """
    TestSetup for CFD TE-1500: Clients not getting DHCP addresses when BLAN0 on primary box in UP
    VXOA-84267
    SPATMN-7896
 
    author: sselvarajan
    """
    def init(self):
        ecva_base_dep_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecva_ne)
        self.ecva_base_dep_data = copy.deepcopy(ecva_base_dep_data)
        ecvc_base_dep_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecvc_ne)
        self.ecvc_base_dep_data = copy.deepcopy(ecvc_base_dep_data)
        self.tg_names = self.get_tgs(self.tb_components)
    
    
    def test_00_TE_1500_vxoa_84267_setup(self):
        """
        TestSetup for TE1500-DHCP relay with VRRP:
            1)Enable Segmentation
            2)Configure SubInterfaces on lan0(in the range of 11-18).
            3)Configure VRRP for all the subInterfaces & lan0 by keeping ECVA as master.
            4)Configure DHCP server on TGb
            5)Configure Relay on subInterfaces
            6)configure overlay tunnels
            7)check the DHCP server reachability from the client
        """
        self.enable_vrf()
        self.step.genInfo("Configure WAN labels on wan0 interface .")
        self.configure_labels(self.ecva_base_dep_data,[self.sps[0]], list(self.wan_labels.values())[0])
        self.configure_labels(self.ecvc_base_dep_data,[self.sps[1]], list(self.wan_labels.values())[0])
        self.disable_HA_dep()
        self.deleteVRRPByRest(self.sps)
        self.config_vrrp(210,self.vrrp_ip,self.sps[0])
        self.config_vrrp(200,self.vrrp_ip,self.sps[1])
        for vlan_id, network in self.vlan_subnets.items():
            self.add_sub_interface(self.sps[0], "lan0",str(list(network.hosts())[1]) , vlan=str(vlan_id))
            self.add_sub_interface(self.sps[1], "lan0",str(list(network.hosts())[2]) , vlan=str(vlan_id))
            self.config_vrrp(210,str(list(network.hosts())[3]),self.sps[0], interface=f"lan0.{vlan_id}")
            self.config_vrrp(200,str(list(network.hosts())[3]),self.sps[1], interface=f"lan0.{vlan_id}", group=str(vlan_id))

        for sp in self.sps:
            sp_json_data = applianceGetBySp(RestURL.DEPLOYMENT, sp)
            self.setupDHCPRelay(sp_json_data, interface=self.relay_dep_data, appliance=sp)
        self.step.genInfo("Configure VLANs on {}.".format(self.dhcp_clnt['name']))
        self.ConfigVlanOnTG(self.dhcp_clnt['tgsess'], "eth1", 8, 11)
        self.SetupDHCPServerOnTG(self.tgs[1]['tgsess'], subnets=self.vlan_subnets)
        self.configOverlay()
        
    
    def tearDown(self):
        pass