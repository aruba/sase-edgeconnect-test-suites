import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_orphan_child_interface_temp import SystemVrfOrphanChildInterfaceTemp


pytestmark = [
    pytest.mark.test_orphan_child_interface,
    pytest.mark.test_tc17_vrf_OCI_BGP_non_def_seg_over_local_vlan_intf
]
class Test17VrfOCIBgpNonDefSegOverLocalVlanIntf(SystemVrfOrphanChildInterfaceTemp, TestCase):
    """
    VXOA-71418: Testcase to orphan child interface for BGP over lan interface belonging to a vlan(with segmentation)
    testcase: 4
    Test steps:
    1. Configure sub interface on lan2 of ecva2 and g1 of vr2 interfaces
    2. Configure BGP on the VR2 with ASN-200 and lan2 interface of ecva2 with ASM-100
    3. Verify BGP peer state is "Established" on ecva2
    4. Update Red segment for vlan interface on ecva2
    5. Make lan2 interface down on ecva2
    6. Verify BGP peer state is "Idle" on ecva2
    7. Make lan2 interface up on ecva2
    8. Verify BGP peer state is "Established" on ecva2
    9. Clean up all the configuration in the teardown
    Update lan0.100 interface vrf as Red
    Category/group: routing, interfaces
    author: Mayur Chavda
    Supported VXOA version: 9.4.1.x
    Feature: Orphan child interface
    """

    def init(self):
        self.sp_bgp_conf_data = [{'segment': self.red_segment,
                                  'sp': self.spa2,
                                  'rtr_id': self.sp_router_id_10[0],
                                  'peers_cnt': 1,
                                  # 'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[6]: 65},
                                  'peer_ip': self.tb_params['VR2-G1'],
                                  'sp_asn': self.sp_asn_no_100,
                                  'peer_asn': self.vr_asn_no_200}]
        self.vr_names = [self.tb_components['VR2']['name']]
        self.peer_ips = [self.vr_sub_intf_ip]
        self.vr_peer_ip = self.tb_params['ecva2-lan2']  # '<redacted-ip>'
        self.spa2_intf_lan2 = self.dep_interfaces[5]
        self.vr1_pwd = ''
        self.interfaces = ['lan2']
        self.vlan_100 = 100
        self.vrfs = [self.red_segment]
        self.zones = [self.dep_zones[0]]

    def test_tc17_vrf_OCI_BGP_non_def_seg_over_local_vlan_intf(self):
        vr1_cmds = ["conf t",
                    "interface %s.%s" % (self.default_vrf_vr_intf_to_sp1, self.vlan_100),
                    "encapsulation dot1q %s" % self.vlan_100,
                    ("ip address %s 255.255.255.252") % self.vr_sub_intf_ip,
                    "end"]
        self.execute_vr_cmd(self.vrs[0]['vr_sess'], vr_config=vr1_cmds)
        self.add_sub_interface(self.spa2, self.sp1_intf_to_default_vrf_vr, self.sp_sub_intf_ip, vlan=self.vlan_100,
                               update_dep=self.update_dep_lan0_100[0], wanNexthop=self.vr_sub_intf_ip, mask=30,
                               zone_update=True)
        self.configBgpOnVr(self.vrs[0]['vr_sess'], rtr_id=self.vr_router_id_20[0], neighbor=self.sp_sub_intf_ip,
                           asn=self.vr_asn_no_200,
                           remote_asn=self.sp_asn_no_100, from_interface=self.vr_sub_intf,
                           networks=[])
        self.configBgpOnSp(self.sp_bgp_conf_data)
        self.addBgpPeersOnSp(self.spa2, segment=self.red_segment, peer_ips=self.peer_ips,
                             peer_asn=self.vr_asn_no_200, local_interface=self.sp_sub_intf)
        self.update_dep_lan0_100 = [
            {"phy_interface": self.interfaces[0],
             "vrf": self.vrfs[0],
             "zone": self.zones[0],
             "vlan": self.vlan_100
             }]
        self.update_deployment_profile_vrf(self.spa2, only_vrf_update=True, interfaces=self.interfaces,
                                           vrfs=self.vrfs, zones=self.zones, sub_int_update=True,
                                           sub_interfaces=self.update_dep_lan0_100)
        self.verifyBgpPeersStateOnSp()
        self.down_interface(self.spa2, self.spa2_intf_lan2)
        self.step.genInfo(self.getInterfaceStatus(self.spa2, self.spa2_intf_lan2))
        self.verifyBgpPeersStateOnSp(bgp_state='Idle')
        self.up_interface(self.spa2, self.spa2_intf_lan2)
        self.verifyBgpPeersStateOnSp()

    def tearDown(self):
        self.up_interface(self.spa2, self.spa2_intf_lan2)
        self.update_deployment_profile_vrf(self.spa2, only_vrf_update=True, interfaces=self.interfaces,
                                           vrfs=['Default'], zones=self.zones)
        self.deleteBgpPeersOnSp(self.spa2, self.red_segment)
        self.removeBgpOnSp(self.sp_bgp_conf_data)
        self.deleteBgpOnVr(vr_session=self.vrs[0]['vr_sess'], vr_asn=self.vr_asn_no_200)
        self.del_sub_interface(self.spa2, self.sp1_intf_to_default_vrf_vr, self.sp_sub_intf_ip, vlan=self.vlan_100)
        vr1_cmds = ["conf t", "no interface %s.%s" % (self.default_vrf_vr_intf_to_sp1, self.vlan_100), "end"]
        self.execute_vr_cmd(self.vrs[0]['vr_sess'], vr_config=vr1_cmds)
