import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_orphan_child_interface_temp import SystemVrfOrphanChildInterfaceTemp

pytestmark = [
    pytest.mark.test_orphan_child_interface,
    pytest.mark.test_tc05_vrf_OCI_OSPF_over_local_intf
]
class Test05VrfOCIOspfOverLocalIntf(SystemVrfOrphanChildInterfaceTemp, TestCase):
    """
    VXOA-71407: Testcase to orphan child interface for OSPF local interface config(without segmentation)
    testcase: 6
    Test steps:
    1. Configure OSPF between g1 of VR2 and lan2 of ecva2
    2. Verify OSPF peer state is "FULL" on ecva2
    3. Make lan2 interface down on ecva2
    4. Verify OSPF is down on ecva2
    5. Make lan2 interface up on ecva2
    6. Verify OSPF peer state is "FULL" on ecva2
    Category/group: routing, interfaces
    author: Mayur Chavda
    Supported VXOA version: 9.4.1.x
    Feature: Orphan child interface
    """

    def init(self):
        self.sp_ospf_conf_data = [{'segment': self.default_segment,
                                   'sp': self.spa2,
                                   'rtr_id': self.sp_router_id_10[0],
                                   'area': self.ospf_area,
                                   'interface': 'lan2',
                                   'peer_ips': [(lab_credentials.get('ip_0747'))],
                                   'neighbors_cnt': 1}]
        self.vr_names = [self.tb_components['VR2']['name']]
        self.spa2_intf_lan2 = self.dep_interfaces[5]
        self.vr_router_id = '.'.join(self.tb_params['ecva2-lan2'].split(".")[:3]) + ".100"
        self.vr_ospf_network = '.'.join(self.tb_params['ecva2-lan2'].split(".")[:3]) + ".0"

    def test_tc05_vrf_OCI_OSPF_over_local_intf(self):
        self.configOspfOnVr(vr_session=self.vrs[0]['vr_sess'], vr_router_id=self.vr_router_id, network=self.vr_ospf_network)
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
