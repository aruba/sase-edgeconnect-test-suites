import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_orphan_child_interface_temp import SystemVrfOrphanChildInterfaceTemp


pytestmark = [
    pytest.mark.test_orphan_child_interface,
    pytest.mark.test_tc22_vrf_OCI_BFD_non_def_seg_over_OSPF_local_intf
]
class Test22VrfOCIBfdNonDefaultSegOverOspfLocalIntf(SystemVrfOrphanChildInterfaceTemp, TestCase):
    """
    VXOA-71422: Testcase to orphan child interface for BGP over VTI interface with passthrough IPSEC IKEv2 tunnel
    testcase: 15
    Test steps:
    1. Configure Red segment for lan2 interface in ecva2
    2. Configure OSPF between g1 of VR2 and lan2 of ecva2
    3. Verify OSPF peer state is "FULL" on ecva2
    4. Enable BFD globally in Red segment and verify it enabled in Red segment on ecva2
    5. Configure BFD on the VR2
    6. Enable BFD flag for OSPF interface on ecva2
    7. Verify OSPF peer state is "FULL" with BFD flag enabled on ecva2
    8. Make lan2 interface down on ecva2
    9. Verify OSPF is down on ecva2
    10. Make lan2 interface up on ecva2
    11. Verify OSPF peer state is "FULL" on ecva2
    12. Clean up all the configuration in the teardown
    Category/group: routing, interface
    author: Mayur Chavda
    Supported VXOA version: 9.4.1.x
    Feature: Orphan child interface
    """

    def init(self):
        self.sp_ospf_conf_data = [{'segment': self.red_segment,
                                   'sp': self.spa2,
                                   'rtr_id': self.sp_router_id_10[0],
                                   'area': self.ospf_area,
                                   'interface': 'lan2',
                                   'peer_ips': [self.tb_params['VR2-G1']],
                                   'neighbors_cnt': 1}]
        self.vr_names = [self.tb_components['VR2']['name']]
        self.spa2_intf_lan2 = self.dep_interfaces[5]
        self.vr_router_id = '.'.join(self.tb_params['ecva2-lan2'].split(".")[:3]) + ".100"
        self.vr_ospf_network = '.'.join(self.tb_params['ecva2-lan2'].split(".")[:3]) + ".0"
        self.interfaces = ['lan2']
        self.vrfs = [self.red_segment]
        self.zones = [self.dep_zones[0]]

    def test_tc22_vrf_OCI_BFD_non_def_seg_over_OSPF_local_intf(self):
        self.update_deployment_profile_vrf(self.spa2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs,
                                           zones=self.zones)
        self.configOspfOnVr(vr_session=self.vrs[0]['vr_sess'], vr_router_id=self.vr_router_id,
                            network=self.vr_ospf_network)
        self.configOspfOnSp(self.sp_ospf_conf_data)
        self.verifyOspfNeighborsStateOnSp()
        self.step.genStep(
            "Enable BFD globally on appliance {} on segment {}".format(self.spa2['name'], self.red_segment))
        self.enable_bfd_globally(self.spa2, segment=self.red_segment, min_tx=300, min_rx=300, multiplier=3)
        self.step.genStep("Verify that BFD got enabled globally on appliance {} on segment {}".format(self.spa2['name'],
                                                                                                      self.red_segment))
        self.verify_global_bfd_config(self.spa2, segment=self.red_segment, enable=True, min_tx=300, min_rx=300,
                                      multiplier=3)
        self.config_bfd_vr(self.vrs[0]['vr_sess'], intf_list=['G1'], ospf_pr=100)
        self.addOspfInterfaceOnSp(self.spa2, interface=self.spa2_intf_lan2, segment=self.red_segment,
                                  area=self.ospf_area, bfd=True)
        retVal = self.verify_bfd_state(self.spa2, segment=self.red_segment, local_ip=self.tb_params['ecva2-lan2'],
                                       remote_ip=self.tb_params['VR2-G1'], local_intf=self.spa2_intf_lan2, state="Up")
        self.step.genInfo(retVal)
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
        self.enable_bfd_globally(self.spa2, enable=False)
        self.unconfig_bfd_vr(self.vrs[0]['vr_sess'], intf_list=['G1'])
        self.deleteOspfOnVr(self.vrs[0]['vr_sess'], ospf_id=100)
        self.removeOspfOnSp(self.sp_ospf_conf_data)
