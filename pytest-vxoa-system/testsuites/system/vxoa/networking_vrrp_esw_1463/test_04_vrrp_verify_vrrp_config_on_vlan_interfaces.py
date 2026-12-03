import re
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.networking_vrrp_esw_1463,
    pytest.mark.test_04_vrrp_verify_vrrp_config_on_vlan_interfaces
]
class test04VrrpVerifyVrrpConfigOnVlanInterfaces(SystemVxoaVRRPTempESW1463, TestCase):
    """
    Steps:--
        1. Create Vlan Interfaces on ECVA & ECVB Update Deployment Profile for ECVA & ECVB with link-local IP Address
        2. Create Vlan Interfaces on TG also
        3. Configure VRRP with VLan Interfaces and add static default routes on TG
        4. Shutdown master vrrp router interface and verify if traffic is switched to backup router with diff scenarios

    Jira Id :-- VXOA-79789
    author: vikas
    Category/group:VRRP
    Feature:VRRP
    CFD: TE-1357
    Supported version: <redacted-ip>


    """
    def setUp(self):
        self.init()
        self.ecva_expected_state = self.drive_data['vrrp_states'][0]
        self.ecvb_expected_state = self.drive_data['vrrp_states'][1]
        self.ecva_lan0_temp_ip = self.drive_data['temp_link_local_ips'][0]
        self.ecvb_lan0_temp_ip = self.drive_data['temp_link_local_ips'][1]
        self.segments_used = self.drive_data['all_segments']
        self.temp_vlan_ip = self.drive_data['temp_vlan_ip_range'][0]
        self.expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone', 'value': 'Default'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone', 'value': 'Default'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0.11'}
        ]
        self.temp_vlan_id = self.drive_data['temp_vlan_id']

    def test_04_vrrp_verify_vrrp_config_on_vlan_interfaces(self):
        self.step.genStep("Add Vlan interfaces on ecva & ecvb")
        for j in self.temp_vlan_id:
            if j == self.temp_vlan_id[0]:
                self.update_deployment_profile(sp=self.sps[0], all_update=False, ip_update=True, interfaces=['lan0'],
                                           ips=[self.ecva_lan0_temp_ip], mask=['27'])
                self.update_vlan_id(sp=self.sps[0],interface='lan0',vlan_id=j)
            else:
                self.add_sub_interface(spa=self.sps[0], iface='lan0', ip=self.temp_vlan_ip + str(j), vlan=str(j),
                                       mask=27, wanNexthop=None,update_dep={},zone_update=False)

        for j in self.temp_vlan_id:
            if j == self.temp_vlan_id[0]:
                self.update_deployment_profile(sp=self.sps[1], all_update=False, ip_update=True, interfaces=['lan0'],
                                           ips=[self.ecvb_lan0_temp_ip], mask=['27'])
                self.update_vlan_id(sp=self.sps[1],interface='lan0',vlan_id=j)
            else:
                self.add_sub_interface(spa=self.sps[1], iface='lan0', ip=self.temp_vlan_ip + str(int(j)+1), vlan=str(j),
                                       mask=27, wanNexthop=None, update_dep={}, zone_update=False)

        self.step.genStep("Add Vlan Interfaces on TGA")
        self.tga_eth1_subnet = re.match(r"(\d+\.\d+\.\d+\.)\d+", self.tb_params['autofeat1-tga-eth1']).group(1)
        self.tg_vlan_ips = []
        for id in self.temp_vlan_id:
            self.step.genInfo(self.tgs['tgsess'].execute(f"vconfig add eth1 {id}"))
            ip = self.tga_eth1_subnet + str(int(id) + 2)
            self.step.genInfo(self.tgs['tgsess'].execute(f"ifconfig eth1.{id} {ip} netmask 255.255.255.224  broadcast {self.tga_eth1_subnet}255 up"))
            self.tg_vlan_ips.append(ip)

        self.step.genStep("Configure VRRP with VLAN interfaces")
        for vip in self.temp_vlan_id:
            self.addVRRP(sp=0 ,vipaddr=self.tga_eth1_subnet + vip +'/27' ,priority=int(
                self.master_prirority),interface='lan0.' + vip)
            self.addVRRP(sp=1, vipaddr=self.tga_eth1_subnet + vip +'/27' ,priority=int(
                self.backup_prirority), interface='lan0.' + vip)
        self.step.genInfo("Waiting for assigning master & backup")
        time.sleep(100)
        self.step.genStep("Add static routes on the TG pointing to Virtual IP")
        for x in reversed(self.temp_vlan_id):
            vip = self.tga_eth1_subnet + x
            self.tgs['tgsess'].execute(f'route add default gw {vip}')
            self.step.genInfo(f'route add default gw {vip}')

        self.step.genStep("Shutdown master vrrp router interface and verify if traffic is switched to backup router")
        self.step.genInfo("Send traffic")
        self.send_traffic(src_sess=self.tgs['tgsess'], dst_ip=self.tb_params['TG2_DPIP'])
        self.verify_flows(sp=self.sps[0], src_ip=self.tg_vlan_ips[0],dst_ip=self.tb_params['TG2_DPIP'],
                          expected_flow_data=self.expected_flow_details)

        self.step.genInfo(f"Bring down the lan0.{self.temp_vlan_id[0]} interface of the ECVA & Verify the traffic switchover")
        self.spsessions[0].execute(f"interface lan0.{self.temp_vlan_id[0]} shut")
        self.step.genInfo("Waiting for 50 seconds for lan interface to go down")
        time.sleep(50)
        self.verify_flows(sp=self.sps[1], src_ip=self.tg_vlan_ips[0],
                          dst_ip=self.tb_params['TG2_DPIP'], expected_flow_data=self.expected_flow_details)

        self.step.genStep(f"Bring down the lan0.{self.temp_vlan_id[0]} interface of ECVB & verify traffic switchover to another VLan "
                          "interface")
        self.spsessions[1].execute(f"interface lan0.{self.temp_vlan_id[0]} shut")
        self.step.genInfo("Waiting for 50 seconds for lan interface to go down")
        time.sleep(50)
        self.expected_flow_details[3]['value'] = f'lan0.{self.temp_vlan_id[1]}'
        self.verify_flows(sp=self.sps[0], src_ip=self.tg_vlan_ips[1],
                          dst_ip=self.tb_params['TG2_DPIP'], expected_flow_data=self.expected_flow_details)

        self.step.genInfo(f"Bring down the lan0.{self.temp_vlan_id[1]} interface of the ECVA & Verify the traffic "
                          f"switchover")
        self.spsessions[0].execute(f"interface lan0.{self.temp_vlan_id[1]} shut")
        self.step.genInfo("Waiting for 20 seconds for lan interface to go down")
        time.sleep(20)
        self.resetFlows(spsessions=[self.spsessions[1], self.spsessions[0]])
        self.verify_flows(sp=self.sps[1], src_ip=self.tg_vlan_ips[1], dst_ip=self.tb_params['TG2_DPIP'],
                          expected_flow_data=self.expected_flow_details)
        self.step.genStep(
            f"Bring down the lan0.{self.temp_vlan_id[1]} interface of ECVB & verify traffic switchover to another VLan "
            "interface")
        self.spsessions[1].execute(f"interface lan0.{self.temp_vlan_id[1]} shut")
        self.step.genInfo("Waiting for 50 seconds for lan interface to go down")
        time.sleep(50)
        self.expected_flow_details[3]['value'] = f'lan0.{self.temp_vlan_id[2]}'
        self.verify_flows(sp=self.sps[0], src_ip=self.tg_vlan_ips[2],
                          dst_ip=self.tb_params['TG2_DPIP'], expected_flow_data=self.expected_flow_details)

        self.step.genInfo(f"Bring down the lan0.{self.temp_vlan_id[2]} interface of the ECVA & Verify the traffic "
                          f"switchover")
        self.spsessions[0].execute(f"interface lan0.{self.temp_vlan_id[2]} shut")
        self.step.genInfo("Waiting for 20 seconds for lan interface to go down")
        time.sleep(20)
        self.resetFlows(spsessions=[self.spsessions[1],self.spsessions[0]])
        self.verify_flows(sp=self.sps[1], src_ip=self.tg_vlan_ips[2], dst_ip=self.tb_params['TG2_DPIP'],
                          expected_flow_data=self.expected_flow_details)

        self.abortTraffic(only_source=True)

    def tearDown(self):
        try:
            self.step.genStep("Remove VLAN interfaces on TG")
            for id in self.temp_vlan_id:
                self.step.genInfo(self.tgs['tgsess'].execute(f"vconfig rem eth1.{id}"))
            for x in self.temp_vlan_id:
                self.spsessions[0].execute(f"no interface lan0.{x} shut")
                self.spsessions[1].execute(f"no interface lan0.{x} shut")
            self.del_sub_interface(self.sps[0], f'lan0', self.temp_vlan_ip +self.temp_vlan_id[1],
                                   vlan=self.temp_vlan_id[1])
            self.del_sub_interface(self.sps[0], f'lan0', self.temp_vlan_ip + self.temp_vlan_id[2],
                                   vlan=self.temp_vlan_id[2])
            self.del_sub_interface(self.sps[1], f'lan0', self.temp_vlan_ip + str(int(self.temp_vlan_id[1])+1),
                                   vlan=self.temp_vlan_id[1])
            self.del_sub_interface(self.sps[1], f'lan0', self.temp_vlan_ip + str(int(self.temp_vlan_id[2])+1),
                                   vlan=self.temp_vlan_id[2])
            self.step.genStep("Remove VRRP Config and Deployment Profile Changes on ECVA & ECVB")
            self.deleteVRRP(sp=0)
            self.deleteVRRP(sp=1)
            self.update_vlan_id(sp=self.sps[0], interface='lan0', vlan_id='0')
            self.update_vlan_id(sp=self.sps[1], interface='lan0', vlan_id='0')
            self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, ip_update=True, interfaces=['lan0'],
                                               ips=[self.tb_params['ecva-lan0-ip']], vrfs=['Default'],
                                               zone_update=True)
            self.update_deployment_profile_vrf(sp=self.sps[1], all_update=False, ip_update=True, interfaces=['lan0'],
                                               ips=[self.tb_params['ecvb-lan0-ip']], vrfs=['Default'],
                                               zone_update=True)
            self.abortTraffic(only_source=True)
            self.step.genInfo('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
