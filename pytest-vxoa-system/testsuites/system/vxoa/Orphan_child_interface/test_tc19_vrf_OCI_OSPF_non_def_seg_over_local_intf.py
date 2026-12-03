import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_orphan_child_interface_temp import SystemVrfOrphanChildInterfaceTemp


pytestmark = [
    pytest.mark.test_orphan_child_interface,
    pytest.mark.test_tc19_vrf_OCI_OSPF_non_def_seg_over_local_intf
]
class Test19VrfOCIOspfNonDefSegOverLocalIntf(SystemVrfOrphanChildInterfaceTemp, TestCase):
    """
    VXOA-71419: Testcase to orphan child interface for OSPF local interface config(with segmentation)
    testcase: 7
    Test steps:
    1. Configure Red segment for lan2 interface in ecva2
    2. Configure OSPF between g1 of VR2 and lan2 of ecva2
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

    def test_tc19_vrf_OCI_OSPF_non_def_seg_over_local_intf(self):
        self.update_deployment_profile_vrf(self.spa2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs,
                                           zones=self.zones)
        self.configOspfOnVr(vr_session=self.vrs[0]['vr_sess'], vr_router_id=self.vr_router_id,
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
        self.update_deployment_profile_vrf(self.spa2, only_vrf_update=True, interfaces=self.interfaces,
                                           vrfs=['Default'], zones=self.zones)
