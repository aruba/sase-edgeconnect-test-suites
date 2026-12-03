import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.networking_vrrp_esw_1463,
    pytest.mark.test_12_vrrp_verify_if_lan_link_local_ip_subnet_shared
]
class test12VrrpVerifyIfLanLinkLocalIpIsSubnetShared(SystemVxoaVRRPTempESW1463, TestCase):
    """
    Steps:--
        1. Update Deployment Profile for ECVA & ECVB with VLAN id
        2. Create a VLAN Interface on TGA with Link Local Ip & add Static route on TG
        3. Configure VRRP on ECVA & ECVB
        4. Verify Routes are Subnet Shared or not on ECVA & Getting Deleted automatically after VRRP Config is Removed

    Jira Id :-- VXOA-79797
    author: vikas
    Category/group:VRRP
    Feature:VRRP
    CFD: TE-1357
    Supported version: <redacted-ip>


    """
    def setUp(self):
        self.init()
        self.temp_vlan_ip = self.drive_data['temp_vlan_ip_range'][0]
        self.temp_vlan_id = self.drive_data['temp_vlan_id'][0]

    def test_12_vrrp_verify_if_lan_link_local_ip_subnet_shared(self):
        self.step.genStep("Update VLAN id on Lan0 interface of ECVA & ECVB")
        self.update_vlan_id(sp=self.sps[0], interface='lan0', vlan_id=self.temp_vlan_id)
        self.update_vlan_id(sp=self.sps[1], interface='lan0', vlan_id=self.temp_vlan_id)

        self.step.genStep("Create a VLAN Interface on TGA with Link-local IP")
        self.step.genInfo(self.tgs['tgsess'].execute(f"vconfig add eth1 {self.temp_vlan_id}"))
        ip = self.temp_vlan_ip + str(int(self.temp_vlan_id) + 3)
        self.step.genInfo(self.tgs['tgsess'].execute(
            f"ifconfig eth1.{self.temp_vlan_id} {ip} netmask 255.255.255.224  broadcast {self.temp_vlan_ip}255 up"))

        self.step.genStep("Add static route on TGA")
        vip = self.temp_vlan_ip + str(int(self.temp_vlan_id) + 4)
        self.tgs['tgsess'].execute(f'route add default gw {vip}')
        self.step.genInfo(f'route add default gw {vip}')

        self.step.genStep("Configure VRRP when LAN Interfaces are configured with link local IP")
        self.configVRRPByRest(sp=0,vipaddr=vip +'/27' ,priority=int(self.master_prirority),
                              interface = f'lan0.{self.temp_vlan_id}')
        self.configVRRPByRest(sp=1, vipaddr=vip +'/27' ,priority=int(self.backup_prirority) ,
                              interface = f'lan0.{self.temp_vlan_id}')
        self.step.genInfo("Waiting for assigning master & backup")
        time.sleep(100)

        self.step.genStep("Verify if Lan Link Local Ip is Subnet shared when VRRP is configured & getting removed "
                          "automatically when VRRP session is deleted")
        self.routes_available = self.spsessions[0].execute('sh subnet configured')
        self.expected_route = self.temp_vlan_ip + "0/27"
        assert_true(self.expected_route in self.routes_available,"Expected route is not present on ECVA")
        self.step.genStep("Remove VRRP Config on ECVA & ECVB")
        self.deleteVRRP(sp=0)
        self.deleteVRRP(sp=1)
        time.sleep(5)
        self.routes_available = self.spsessions[0].execute('sh subnet configured')
        assert_true(self.expected_route not in self.routes_available, "Expected route is present on ECVA even after "
                                                                      "VRRP config is removed")

    def tearDown(self):
        try:
            self.step.genStep("Remove VRRP Config and Deployment Profile Changes on ECVA & ECVB")
            self.deleteVRRP(sp=0)
            self.deleteVRRP(sp=1)
            self.update_vlan_id(sp=self.sps[0], interface='lan0', vlan_id='0')
            self.update_vlan_id(sp=self.sps[1], interface='lan0', vlan_id='0')
            self.step.genInfo(self.tgs['tgsess'].execute(f"vconfig rem eth1.{self.temp_vlan_id}"))
            self.step.genInfo('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)