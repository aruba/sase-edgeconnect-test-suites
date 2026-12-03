import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_orphan_child_interface_temp import SystemVrfOrphanChildInterfaceTemp


pytestmark = [
    pytest.mark.test_orphan_child_interface,
    pytest.mark.test_tc01_vrf_OCI_BGP_over_local_intf
]
class Test01VrfOCIBgpOverLocalIntf(SystemVrfOrphanChildInterfaceTemp, TestCase):
    """
    VXOA-71403: Testcase to orphan child interface for BGP local interface config(without segmentation).
    testcase: 1
    Test steps:
    1. Configure BGP on the VR2 with ASN-200 and lan2 interface of ecva2 with ASM-100
    2. Verify BGP peer state is "Established" on ecva2
    3. Make lan2 interface down on ecva2
    4. Verify BGP peer state is "Idle" on ecva2
    5. Make lan2 interface up on ecva2
    6. Verify BGP peer state is "Established" on ecva2
    Category/group: routing, interfaces
    author: Mayur Chavda
    Supported VXOA version: 9.4.1.x
    Feature: Orphan child interface
    """

    def init(self):
        self.sp_bgp_conf_data = [{'segment': self.default_segment,
                                  'sp': self.spa2,
                                  'rtr_id': self.sp_router_id_10[0],
                                  'peers_cnt': 1,
                                  # 'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[6]: 65},
                                  'peer_ip': self.tb_params['VR2-G1'],
                                  'sp_asn': self.sp_asn_no_100,
                                  'peer_asn': self.vr_asn_no_200}]
        self.vr_names = [self.tb_components['VR2']['name']]
        self.peer_ips = [self.tb_params['VR2-G1']]
        self.vr_peer_ip = self.tb_params['ecva2-lan2']  # '<redacted-ip>'
        self.spa2_intf_lan2 = self.dep_interfaces[5]
        self.vr1_pwd = ''

    def test_tc01_vrf_OCI_BGP_over_local_intf(self):
        self.configBgpOnVr(self.vrs[0]['vr_sess'], rtr_id=self.vr_router_id_20[0],
                           neighbor=self.tb_params['ecva2-lan2'],
                           asn=self.vr_asn_no_200,
                           remote_asn=self.sp_asn_no_100, from_interface='lan2',
                           networks=[])

        self.configBgpOnSp(self.sp_bgp_conf_data)
        self.addBgpPeersOnSp(self.spa2, segment=self.default_segment, peer_ips=self.peer_ips,
                             peer_asn=self.vr_asn_no_200, local_interface=self.spa2_intf_lan2)
        self.verifyBgpPeersStateOnSp()
        self.down_interface(self.spa2, self.spa2_intf_lan2)
        self.step.genInfo(self.getInterfaceStatus(self.spa2, self.spa2_intf_lan2))
        self.verifyBgpPeersStateOnSp(bgp_state='Idle')
        self.up_interface(self.spa2, self.spa2_intf_lan2)
        self.verifyBgpPeersStateOnSp()

    def tearDown(self):
        self.up_interface(self.spa2, self.spa2_intf_lan2)
        self.deleteBgpPeersOnSp(self.spa2, self.default_segment)
        self.removeBgpOnSp(self.sp_bgp_conf_data)
        self.deleteBgpOnVr(vr_session=self.vrs[0]['vr_sess'], vr_asn=self.vr_asn_no_200)
