import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.networking_vrrp_esw_1463,
    pytest.mark.test_06_vrrp_verify_vrrp_config_on_vlan_interfaces_diff_zones
]
class test06VrrpVerifyVrrpConfigOnVlanInterfacesDiffNonDefaultSegment(SystemVxoaVRRPTempESW1463, TestCase):
    """
    Steps:--
        1. Create Vlan Interfaces on ECVA & ECVB Update Deployment Profile for ECVA & ECVB with link-local IP Address &
            Zones
        2. Create Vlan Interfaces on TG also
        3. Configure VRRP with VLan Interfaces and add static default routes on TG
        4. Shutdown master vrrp router interface and verify if traffic is switched to backup router with diff scenarios

    Jira Id :-- VXOA-79791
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
        self.zones_used = self.drive_data['all_zones']
        self.expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone',
             'value': self.zones_used[0]},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone',
             'value': self.zones_used[1]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
             'value': self.segments_used[0]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment',
             'value': self.segments_used[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0.33'}
        ]
        self.temp_vlan_id = self.drive_data['temp_vlan_id']
        self.tgc_subnet = self.get_network_address(self.tb_params['ecvc-lan0-ip'], '24')

    def test_06_vrrp_verify_vrrp_config_on_vlan_interfaces_diff_zones(self):
        self.step.genStep("Add Vlan interfaces on ecva & ecvb")
        for j in self.temp_vlan_id:
            if j == self.temp_vlan_id[0]:
                self.update_deployment_profile(sp=self.sps[0], all_update=False, ip_update=True, interfaces=['lan0'],
                                               ips=[self.ecva_lan0_temp_ip], mask=['27'])
                self.update_vlan_id(sp=self.sps[0], interface='lan0', vlan_id=j)
            else:
                self.add_sub_interface(spa=self.sps[0], iface='lan0', ip=self.temp_vlan_ip + str(j), vlan=str(j),
                                       mask=27, wanNexthop=None, update_dep={}, zone_update=False)

        for j in self.temp_vlan_id:
            if j == self.temp_vlan_id[0]:
                self.update_deployment_profile(sp=self.sps[1], all_update=False, ip_update=True, interfaces=['lan0'],
                                               ips=[self.ecvb_lan0_temp_ip], mask=['27'])
                self.update_vlan_id(sp=self.sps[1], interface='lan0', vlan_id=j)
            else:
                self.add_sub_interface(spa=self.sps[1], iface='lan0', ip=self.temp_vlan_ip + str(int(j) + 1),
                                       vlan=str(j),
                                       mask=27, wanNexthop=None, update_dep={}, zone_update=False)
        self.step.genStep("Update Segment for ECVA , ECVB & ECVC")
        sub_int_update_prof_1 = [
            {"phy_interface": "lan0",
             "vrf": self.segments_used[0],
             "label": "",
             "fwmode": "",
             "zone": self.zones_used[0],
             "vlan": self.temp_vlan_id[1]},
            {"phy_interface": "lan0",
             "vrf": "Default",
             "label": "",
             "fwmode": "",
             "zone": self.zones_used[0],
             "vlan": self.temp_vlan_id[2]}]

        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, interfaces=['lan0'],
                                           vrfs=[self.segments_used[0]], zone_update=True, sub_int_update=True,
                                           sub_interfaces=sub_int_update_prof_1,zones=[self.zones_used[0]])
        sub_int_update_prof_1[0]['zone'] = sub_int_update_prof_1[1]['zone'] = self.zones_used[0]
        self.update_deployment_profile_vrf(sp=self.sps[1], all_update=False, interfaces=['lan0'],
                                           vrfs=[self.segments_used[0]], zone_update=True, sub_int_update=True,
                                           sub_interfaces=sub_int_update_prof_1,zones=[self.zones_used[0]])

        self.update_deployment_profile_vrf(sp=self.sps[2], all_update=False, interfaces=['lan0'],
                                           vrfs=[self.segments_used[1]], zone_update=True,zones=[self.zones_used[1]])

        self.step.genStep("Add Vlan Interfaces on TGA")
        self.tga_eth1_subnet = re.match(r"(\d+\.\d+\.\d+\.)\d+", self.tb_params['autofeat1-tga-eth1']).group(1)
        self.tg_vlan_ips = []
        for id in self.temp_vlan_id:
            self.step.genInfo(self.tgs['tgsess'].execute(f"vconfig add eth1 {id}"))
            ip = self.tga_eth1_subnet + str(int(id) + 2)
            self.step.genInfo(self.tgs['tgsess'].execute(
                f"ifconfig eth1.{id} {ip} netmask 255.255.255.224  broadcast {self.tga_eth1_subnet}255 up"))
            self.tg_vlan_ips.append(ip)

        self.step.genStep("Configure VRRP with VLAN interfaces")
        for vip in self.temp_vlan_id:
            self.addVRRP(sp=0, vipaddr=self.tga_eth1_subnet + vip + '/27', priority=int(
                self.master_prirority), interface='lan0.' + vip)
            self.addVRRP(sp=1, vipaddr=self.tga_eth1_subnet + vip + '/27', priority=int(
                self.backup_prirority), interface='lan0.' + vip)
        self.step.genInfo("Waiting for assigning master & backup")
        time.sleep(60)
        self.step.genStep("Add static routes on the TG pointing to Virtual IP")
        for x in reversed(self.temp_vlan_id):
            vip = self.tga_eth1_subnet + x
            self.tgs['tgsess'].execute(f'route add default gw {vip}')
            self.step.genInfo(f'route add default gw {vip}')

        self.step.genStep("Add DNAT Rule, add security policy & Enable Subnet Sharing")
        self.addIntersegment_DNAT(src_segment=self.segments_used[0], dst_segment=self.segments_used[1],
                                  dst_ip=self.tgc_subnet + '/24')
        self.addIntersegment_DNAT(src_segment="Default", dst_segment=self.segments_used[1],
                                  dst_ip=self.tgc_subnet + '/24')
        self.step.genStep("Add firewall Zone Policies")
        self.addSecurityPolicy_vrf(src_zone=self.zones_used[0], dst_zone=self.zones_used[1],
                                   src_segment=self.segments_used[0], dst_segment=self.segments_used[1], action="allow")
        self.addSecurityPolicy_vrf(src_zone=self.zones_used[0], dst_zone=self.zones_used[1],
                                   src_segment="Default", dst_segment=self.segments_used[1], action="allow")
        self.enableSubnetSharing_vrf()
        time.sleep(30)
        self.step.genStep(f"Verify Traffic from {self.zones_used[0]} Zone {self.segments_used[0]} segment to "
                          f"{self.zones_used[1]} Zone {self.segments_used[1]} Segment ")
        self.step.genInfo("Send traffic")
        self.tgs['tgsess'].execute(
            f"nohup ping {self.tb_params['autofeat1-tgc-eth1']} -I eth1.{self.temp_vlan_id[1]} &")
        self.verify_flows(sp=self.sps[0], src_ip=self.tg_vlan_ips[1], dst_ip=self.tb_params['TG2_DPIP'],
                          expected_flow_data=self.expected_flow_details)
        self.tgs['tgsess'].execute(f"killall ping")
        self.resetFlows(spsessions=[self.spsessions[0]])

        self.step.genStep(f"Verify Traffic from {self.zones_used[0]} Zone Default segment to "
                          f"{self.zones_used[1]} Zone {self.segments_used[1]} Segment ")
        self.step.genInfo("Send traffic")
        self.expected_flow_details[3]['value'] = "Default"
        self.expected_flow_details[5]['value'] = f'lan0.{self.temp_vlan_id[2]}'
        self.tgs['tgsess'].execute(
            f"nohup ping {self.tb_params['autofeat1-tgc-eth1']} -I eth1.{self.temp_vlan_id[2]} &")
        self.verify_flows(sp=self.sps[0], src_ip=self.tg_vlan_ips[2], dst_ip=self.tb_params['TG2_DPIP'],
                          expected_flow_data=self.expected_flow_details)
        self.step.genInfo(f"Bring down the lan0.{self.temp_vlan_id[2]} interface of the ECVA & Verify the traffic "
                          f"switchover")
        self.spsessions[0].execute(f"interface lan0.{self.temp_vlan_id[2]} shut")
        self.step.genInfo("Waiting for 30 seconds for lan interface to go down")
        time.sleep(30)
        self.verify_flows(sp=self.sps[1], src_ip=self.tg_vlan_ips[2], dst_ip=self.tb_params['TG2_DPIP'],
                          expected_flow_data=self.expected_flow_details)
        self.tgs['tgsess'].execute(f"killall ping")
        self.resetFlows(spsessions=[self.spsessions[0]])
        self.spsessions[0].execute(f"no interface lan0.{self.temp_vlan_id[2]} shut")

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
            self.update_deployment_profile_vrf(sp=self.sps[2], all_update=False, interfaces=['lan0'], vrfs=["Default"]
                                               , zone_update=True)
            self.tgs['tgsess'].execute(f"killall ping")
            self.deleteIntersegment_DNAT(segment=self.segments_used[0])
            self.deleteIntersegment_DNAT(segment="Default")
            self.del_security_policies(src_seg="Default", dst_seg=self.segments_used[1])
            self.del_security_policies(src_seg=self.segments_used[0], dst_seg=self.segments_used[1])
            self.step.genInfo('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
