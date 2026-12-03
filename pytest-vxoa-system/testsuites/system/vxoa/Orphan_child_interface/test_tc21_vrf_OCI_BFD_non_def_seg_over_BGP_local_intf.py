import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_orphan_child_interface_temp import SystemVrfOrphanChildInterfaceTemp


pytestmark = [
    pytest.mark.test_orphan_child_interface,
    pytest.mark.test_tc21_vrf_OCI_BFD_non_def_seg_over_BGP_local_intf
]
class Test21VrfOCIBfdNonDefaultSegOverBgpLocalIntf(SystemVrfOrphanChildInterfaceTemp, TestCase):
    """
    VXOA-71421: Testcase to orphan child interface for BFD over BGP(without segmentation)
    testcase: 14
    Test steps:
    1. Configure Red segment for lan2 interface in ecva2
    2. Configure BGP on the VR2 with ASN-200 and lan2 interface in Red segment of ecva2 with ASM-100
    3. Verify BGP peer state is "Established" on ecva2
    4. Enable BFD globally in Red segment and verify it enabled on ecva2
    5. Configure BFD on the VR2
    6. Enable BFD flag for bgp neighbor on ecva2
    7. Verify BGP peer state is "Established" with BFD flag enabled on ecva2
    8. Make lan2 interface down on ecva2
    9. Verify BGP peer state is "Idle" on ecva2
    10. Make lan2 interface up on ecva2
    11. Verify BGP peer state is "Established" and BFD is Up on ecva2
    12. Clean up all the configuration in the teardown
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
                                  'peer_ip': self.tb_params['VR2-G1'],
                                  'sp_asn': self.sp_asn_no_100,
                                  'peer_asn': self.vr_asn_no_200}]
        self.vr_names = [self.tb_components['VR2']['name']]
        self.peer_ips = [self.tb_params['VR2-G1']]
        self.vr_peer_ip = self.tb_params['ecva2-lan2']  # '<redacted-ip>'
        self.spa2_intf_lan2 = self.dep_interfaces[5]
        self.vr1_pwd = ''
        self.interfaces = ['lan2']
        self.vrfs = [self.red_segment]
        self.zones = [self.dep_zones[0]]

    def test_tc21_vrf_OCI_BFD_non_def_seg_over_BGP_local_intf(self):
        self.update_deployment_profile_vrf(self.spa2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs,
                                           zones=self.zones)
        self.configBgpOnVr(self.vrs[0]['vr_sess'], rtr_id=self.vr_router_id_20[0],
                           neighbor=self.tb_params['ecva2-lan2'], asn=self.vr_asn_no_200,
                           remote_asn=self.sp_asn_no_100, from_interface=self.spa2_intf_lan2, networks=[])

        self.configBgpOnSp(self.sp_bgp_conf_data)
        self.addBgpPeersOnSp(self.spa2, segment=self.red_segment, peer_ips=self.peer_ips,
                             peer_asn=self.vr_asn_no_200, local_interface=self.spa2_intf_lan2)
        self.verifyBgpPeersStateOnSp()
        self.step.genStep(
            "Enable BFD globally on appliance {} on segment {}".format(self.spa2['name'], self.red_segment))
        self.enable_bfd_globally(self.spa2, segment=self.red_segment, min_tx=300, min_rx=300, multiplier=3)
        self.step.genStep("Verify that BFD got enabled globally on appliance {} on segment {}".format(self.spa2['name'],
                                                                                                      self.red_segment))
        self.verify_global_bfd_config(self.spa2, segment=self.red_segment, enable=True, min_tx=300, min_rx=300,
                                      multiplier=3)
        self.config_bfd_vr(self.vrs[0]['vr_sess'], intf_list=['G1'], ospf_pr=100)
        self.configBfdOverBgpOnVr(self.vrs[0]['vr_sess'], neighbor=self.tb_params['ecva2-lan2'], asn=self.vr_asn_no_200)
        self.addBgpPeersOnSp(self.spa2, segment=self.red_segment, peer_ips=self.peer_ips,
                             peer_asn=self.vr_asn_no_200, local_interface=self.spa2_intf_lan2, bfd=True)
        retVal = self.verify_bfd_state(self.spa2, segment=self.red_segment, local_ip=self.tb_params['ecva2-lan2'],
                                       remote_ip=self.tb_params['VR2-G1'], local_intf="any", state="Up")
        self.step.genInfo(retVal)
        self.down_interface(self.spa2, self.spa2_intf_lan2)
        self.step.genInfo(self.getInterfaceStatus(self.spa2, self.spa2_intf_lan2))
        self.verifyBgpPeersStateOnSp(bgp_state='Idle')
        self.up_interface(self.spa2, self.spa2_intf_lan2)
        self.verifyBgpPeersStateOnSp()
        retVal = self.verify_bfd_state(self.spa2, segment=self.red_segment, local_ip=self.tb_params['ecva2-lan2'],
                                       remote_ip=self.tb_params['VR2-G1'], local_intf="any", state="Up")
        self.step.genInfo(retVal)

    def tearDown(self):
        self.up_interface(self.spa2, self.spa2_intf_lan2)
        self.update_deployment_profile_vrf(self.spa2, only_vrf_update=True, interfaces=self.interfaces,
                                           vrfs=['Default'], zones=self.zones)
        self.enable_bfd_globally(self.spa2, enable=False)
        self.unconfig_bfd_vr(self.vrs[0]['vr_sess'], intf_list=['G1'])
        self.deleteBgpPeersOnSp(self.spa2, self.red_segment)
        self.removeBgpOnSp(self.sp_bgp_conf_data)
        self.deleteBgpOnVr(vr_session=self.vrs[0]['vr_sess'], vr_asn=self.vr_asn_no_200)
