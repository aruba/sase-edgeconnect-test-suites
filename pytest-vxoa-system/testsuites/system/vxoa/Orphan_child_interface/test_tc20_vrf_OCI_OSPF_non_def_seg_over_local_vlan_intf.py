import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_orphan_child_interface_temp import SystemVrfOrphanChildInterfaceTemp


pytestmark = [
    pytest.mark.test_orphan_child_interface,
    pytest.mark.test_tc20_vrf_OCI_OSPF_non_def_sef_over_local_vlan_intf
]
class Test20VrfOCIOspfNonDefSegOverVlanIntf(SystemVrfOrphanChildInterfaceTemp, TestCase):
    """
    VXOA-71420: Testcase to orphan child interface for OSPF over lan interface belonging to a vlan(with segmentation)
    testcase: 9
    Test steps:
    1. Configure sub interface on lan2 of ecva2 and g1 of vr2 interfaces
    4. Update Red segment for vlan interface on ecva2
    2. Configure OSPF between vlan interfaces of VR2 and  ecva2
    3. Verify OSPF peer state is "FULL" on ecva2
    4. Make lan2 interface down on ecva2
    5. Verify OSPF is down on ecva2
    6. Make lan2 interface up on ecva2
    7. Verify OSPF peer state is "FULL" on ecva2
    8. Clean up all the configuration in the teardown
    Category/group: routing, interfaces
    author: Mayur Chavda
    Supported VXOA version: 9.4.1.x
    Feature: Orphan child interface
    """

    def init(self):
        self.sp_ospf_conf_data = [{'segment': self.red_segment,
                                   'sp': self.spa2,
                                   'rtr_id': self.sp_router_id_10[0],
                                   'area': self.ospf_area,
                                   'interface': self.sp_sub_intf,
                                   'peer_ips': [self.sp_sub_intf_ip],
                                   'neighbors_cnt': 1}]
        self.vr_names = [self.tb_components['VR2']['name']]
        self.spa2_intf_lan2 = self.dep_interfaces[5]
        self.vr_router_id = '.'.join(self.sp_sub_intf_ip.split(".")[:3]) + ".100"
        self.vr_ospf_network = '.'.join(self.sp_sub_intf_ip.split(".")[:3]) + ".0"
        self.interfaces = ['lan2']
        self.vlan_100 = 100
        self.vrfs = [self.red_segment]
        self.zones = [self.dep_zones[0]]

    def test_tc20_vrf_OCI_OSPF_non_def_sef_over_local_vlan_intf(self):
        vr1_cmds = ["conf t",
                    "no interface {}.{}".format(self.default_vrf_vr_intf_to_sp1, self.vlan_100),
                    "interface {}.{}".format(self.default_vrf_vr_intf_to_sp1, self.vlan_100),
                    "encapsulation dot1q {}".format(self.vlan_100),
                    "ip address {} 255.255.255.252".format(self.vr_sub_intf_ip),
                    "end"]
        self.execute_vr_cmd(self.vrs[0]['vr_sess'], vr_config=vr1_cmds)
        self.add_sub_interface(self.spa2, self.sp1_intf_to_default_vrf_vr, self.sp_sub_intf_ip, vlan=self.vlan_100,
                               update_dep=self.update_dep_lan0_100[0], wanNexthop=self.vr_sub_intf_ip, mask=30,
                               zone_update=True)
        self.configOspfOnVr(vr_session=self.vrs[0]['vr_sess'], vr_router_id=self.vr_router_id_20[0],
                            network=self.vr_ospf_network)
        self.update_dep_lan0_100 = [
            {"phy_interface": self.interfaces[0],
             "vrf": self.vrfs[0],
             "zone": self.zones[0],
             "vlan": self.vlan_100
             }]
        self.update_deployment_profile_vrf(self.spa2, only_vrf_update=True, interfaces=self.interfaces,
                                           vrfs=self.vrfs, zones=self.zones, sub_int_update=True,
                                           sub_interfaces=self.update_dep_lan0_100)
        self.configOspfOnSp(self.sp_ospf_conf_data)
        self.verifyOspfNeighborsStateOnSp()
        self.down_interface(self.spa2, self.spa2_intf_lan2)
        data = self.getInterfaceStatus(self.spa2, self.spa2_intf_lan2)
        self.step.genInfo(data)
        self.verifyOspfNeighborsStateOnSp(ospf_neighbor_count=0)
        self.up_interface(self.spa2, self.spa2_intf_lan2)
        self.verifyOspfNeighborsStateOnSp()

    def tearDown(self):
        self.up_interface(self.spa2, self.spa2_intf_lan2)
        self.update_deployment_profile_vrf(self.spa2, only_vrf_update=True, interfaces=self.interfaces,
                                           vrfs=['Default'], zones=self.zones)
        self.deleteOspfOnVr(self.vrs[0]['vr_sess'])
        self.removeOspfOnSp(self.sp_ospf_conf_data)
        self.del_sub_interface(self.spa2, self.sp1_intf_to_default_vrf_vr, self.sp_sub_intf_ip, vlan=self.vlan_100)
        vr1_cmds = ["conf t", "no interface %s.%s" % (self.default_vrf_vr_intf_to_sp1, self.vlan_100), "end"]
        self.execute_vr_cmd(self.vrs[0]['vr_sess'], vr_config=vr1_cmds)
