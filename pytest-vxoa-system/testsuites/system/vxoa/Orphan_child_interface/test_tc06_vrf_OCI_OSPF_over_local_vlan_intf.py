import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_orphan_child_interface_temp import SystemVrfOrphanChildInterfaceTemp


pytestmark = [
    pytest.mark.test_orphan_child_interface,
    pytest.mark.test_tc06_vrf_OCI_OSPF_over_local_vlan_intf
]
class Test06VrfOCIOspfOverLocalVlanIntf(SystemVrfOrphanChildInterfaceTemp, TestCase):
    """
    VXOA-71408: Testcase to orphan child interface for OSPF over lan interface belonging to a vlan(without segmentation)
    testcase: 8
    Test steps:
    1. Configure sub interface on lan2 of ecva2 and g1 of vr2 interfaces
    2. Configure OSPF between vlan interfaces of VR2 and  ecva2
    3. Verify OSPF peer state is "FULL" on ecva2
    4. Make lan2 interface down on ecva2
    5. Verify OSPF is down on ecva2
    6. Make lan2 interface up on ecva2
    7. Verify OSPF peer state is "FULL" on ecva2
    Category/group: routing, interface
    author: Mayur Chavda
    Supported VXOA version: 9.4.1.x
    Feature: Orphan child interface
    """

    def init(self):
        self.sp_ospf_conf_data = [{'segment': self.default_segment,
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

    def test_tc06_vrf_OCI_OSPF_over_local_vlan_intf(self):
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
        self.deleteOspfOnVr(self.vrs[0]['vr_sess'])
        self.removeOspfOnSp(self.sp_ospf_conf_data)
        self.del_sub_interface(self.spa2, self.sp1_intf_to_default_vrf_vr, self.sp_sub_intf_ip, vlan=self.vlan_100)
        vr1_cmds = ["conf t", "no interface %s.%s" % (self.default_vrf_vr_intf_to_sp1, self.vlan_100), "end"]
        self.execute_vr_cmd(self.vrs[0]['vr_sess'], vr_config=vr1_cmds)
