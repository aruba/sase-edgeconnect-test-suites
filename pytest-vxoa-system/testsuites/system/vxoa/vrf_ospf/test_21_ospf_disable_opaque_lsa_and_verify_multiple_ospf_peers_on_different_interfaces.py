import lab_credentials
import pytest
import time

from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_21_ospf_disable_opaque_lsa_and_verify_multiple_ospf_peers_on_different_interfaces
]
class test_21_ospf_disable_opaque_lsa_and_verify_multiple_ospf_peers_on_different_interfaces\
            (SystemVxoaOspfVrf, unittest.TestCase):
    """
    VXOA-61779 -New UI changes for BGP and OSPF Pages

    Disable "opaque lsa support" and verify OSPF neighbor states for multiple peers on different interfaces

    Test bed: SQA_Auto_VRF6, Appliance B
    Default segment on lan1
    Red segment on lan2
    Green Segment on lan3

    author: sselvarajan
    """

    def init(self):
        self.vr_names = [self.tb_vrs[3], self.tb_vrs[4], self.tb_vrs[8]]  # using VR4, VR5 and VR9
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.exp_rts_in_default_seg = self.vr4_static_rts
        self.exp_rts_in_red_seg = self.vr5_static_rts
        self.exp_rts_in_green_seg = self.vr9_static_rts
        self.default_seg_vr4 = self.vrs[0]
        self.red_seg_vr5 = self.vrs[1]
        self.green_seg_vr9 = self.vrs[2]
        self.rtr_id = (lab_credentials.get('ip_2425'))
        self.reboot_cnt = 2
        self.ospf_on_vr = {
            '0': {
                'process_id': self.ospf_proc_id,
                'router_id': self.vr_g1_ips[3],
                'redistribute': [['connected'],
                                 ['static']],
                'auth': [
                    [self.ospf_area, 'None', self.vr_intfs[0]]
                ],
                'network': [
                    [self.ecvb_lan_nw_ids[1], self.ospf_wildcard_mask, self.ospf_area]
                ]
            },
            '1': {
                'process_id': self.ospf_proc_id,
                'router_id': self.vr_g1_ips[4],
                'redistribute': [['connected'],
                                 ['static']],
                'auth': [
                    [self.ospf_area, 'None', self.vr_intfs[0]]
                ],
                'network': [
                    [self.ecvb_lan_nw_ids[2], self.ospf_wildcard_mask, self.ospf_area]
                ]
            },
            '2': {
                'process_id': self.ospf_proc_id,
                'router_id': self.vr_g1_ips[8],
                'redistribute': [['connected'],
                                 ['static']],
                'auth': [
                    [self.ospf_area, 'None', self.vr_intfs[0]]
                ],
                'network': [
                    [self.ecvb_lan_nw_ids[3], self.ospf_wildcard_mask, self.ospf_area]
                ]
            }
        }

    def test_21_ospf_disable_opaque_lsa_and_verify_multiple_ospf_peers_on_different_interfaces(self):
        self.update_deployment_profile_vrf(self.app_b, interfaces=[self.drive_data['ecvb_interfaces'][-1]],
                                           vrfs=[self.green_segment])
        self.configOspfOnVR()
        for segment in self.segments:
            self.deleteOspfInterface(self.app_b, segment)
            self.deleteAreas(self.app_b, segment)

        self.step.genStep("Configure ospf peer on default segment with opaque LSA support disabled")
        self.configOspf(self.app_b, segment=self.default_segment, opaque_enable=False)
        self.addArea(self.app_b, segment=self.default_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[4], segment=self.default_segment)

        self.step.genStep("Configure ospf peer on red segment with opaque LSA support disabled")
        self.configOspf(self.app_b, segment=self.red_segment, rtr_id=self.rtr_id, opaque_enable=False)
        self.addArea(self.app_b, segment=self.red_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[5], segment=self.red_segment)  # lan2

        self.step.genStep("Configure ospf peer on green segment with opaque LSA support disabled")
        self.configOspf(self.app_b, segment=self.green_segment, opaque_enable=False)
        self.addArea(self.app_b, segment=self.green_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[6], segment=self.green_segment)  # lan3

        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.default_segment,
                                                  neighbors=[self.vr_g1_ips[3]]))
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.red_segment,
                                                  neighbors=[self.vr_g1_ips[4]]))
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.green_segment,
                                                  neighbors=[self.vr_g1_ips[8]]))
        self.step.genStep("Verify no opaque area for default segment in appliance".format(self.app_b['name']))
        assert_false(all(self.VerifyOSPF_opaque_support(self.app_b_session, segment="Default",
                                                        rtr_id=self.rtr_id, area="0")))

        self.step.genStep("Verify no opaque area for Red segment in appliance".format(self.app_b['name']))
        assert_false(all(self.VerifyOSPF_opaque_support(self.app_b_session, segment="Red",
                                                        rtr_id=self.rtr_id, area="0")))
        self.step.genStep("Verify no opaque area for Green segment in appliance".format(self.app_b['name']))
        assert_false(all(self.VerifyOSPF_opaque_support(self.app_b_session, segment="Green",
                                                        rtr_id=self.rtr_id, area="0")))

    def tearDown(self):
        try:
            self.update_deployment_profile_vrf(self.app_b, interfaces=[self.drive_data['ecvb_interfaces'][-1]],
                                               vrfs=[self.red_segment])
            self.removeOspfOnVRs()
            for segment in self.segments:
                self.disableOspf(self.app_b, segment)
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as error:
            self.step.genWarning("Exception: %s" % error)
