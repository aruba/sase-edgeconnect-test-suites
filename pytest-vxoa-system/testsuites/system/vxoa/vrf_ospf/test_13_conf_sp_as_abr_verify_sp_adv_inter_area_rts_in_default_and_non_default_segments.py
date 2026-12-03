import lab_credentials
import pytest
import time

from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_13_conf_sp_as_abr_verify_sp_adv_inter_area_rts_in_default_and_non_default_segments
]
class TestConfSpAsAbrVerifySpAdvInterAreaRtsInDefaultAndNonDefaultSegments(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58407: Configure appliance as ABR; Verify appliance advertises IR (Inter-area Routes) to peers across areas..
    (Note: We don't support virtual links; so appliance can only be ABR/ASBR, if the appliance in given area is directly connected to backbone area 0)
    Test bed: SQA_Auto_VRF6
    Default segment on wan2 and lan1: Area 0 between Appliance B and VR7, Area 1 between Appliance B and VR4, Area 2 between VR7 and VR8.
    Red segment on lan2 and lan3: Area 0 between Appliance B and VR5, Area 1 between Appliance B and VR9, Area 2 between VR5 and VR6.
    author: npadala
    """

    def init(self):
        self.vr_names = [self.tb_vrs[6], self.tb_vrs[3], self.tb_vrs[7], self.tb_vrs[4], self.tb_vrs[8], self.tb_vrs[5]]  # using VR7, VR4, VR8, VR5, VR9 and VR6
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.def_seg_vr7 = self.vrs[0]
        self.def_seg_vr4 = self.vrs[1]
        self.def_seg_vr8 = self.vrs[2]
        self.red_seg_vr5 = self.vrs[3]
        self.red_seg_vr9 = self.vrs[4]
        self.red_seg_vr6 = self.vrs[5]
        self.app_b_areas = [('0.0.0.0'), (lab_credentials.get('ip_0001'))]
        self.vr_areas = [0, 1, 2]
        self.segments = self.segments[:-1]  # using only Default and Red segments in this test case
        self.vr6_nw_id = '.'.join(self.vr_g1_ips[5].split('.')[:-1] + ['0'])
        self.vr8_nw_id = '.'.join(self.vr_g1_ips[7].split('.')[:-1] + ['0'])
        self.exp_ia_rts_in_vrs_def_segment = [[self.def_seg_vr7, [self.ecvb_lan_nw_ids[1]]],
                                              [self.def_seg_vr4, [self.ecvb_wan_nw_ids[2], self.vr8_nw_id]],
                                              [self.def_seg_vr8, [self.ecvb_lan_nw_ids[1], self.ecvb_wan_nw_ids[2]]]]
        self.exp_ia_rts_in_vrs_red_segment = [[self.red_seg_vr5, [self.ecvb_lan_nw_ids[3]]],
                                              [self.red_seg_vr9, [self.ecvb_lan_nw_ids[2], self.vr6_nw_id]],
                                              [self.red_seg_vr6, [self.ecvb_lan_nw_ids[3], self.ecvb_lan_nw_ids[2]]]]
        self.ospf_on_vr = {
                            '0': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[6],  # VR7
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_wan_nw_ids[2], self.ospf_wildcard_mask, self.vr_areas[0]],
                                    [self.vr8_nw_id, self.ospf_wildcard_mask, self.vr_areas[2]]
                                ]
                            },
                            '1': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[3],  # VR4
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_lan_nw_ids[1], self.ospf_wildcard_mask, self.vr_areas[1]]
                                ]
                            },
                            '2': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[7],  # VR8
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.vr8_nw_id, self.ospf_wildcard_mask, self.vr_areas[2]]
                                ]
                            },
                            '3': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[4],  # VR5
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_lan_nw_ids[2], self.ospf_wildcard_mask, self.vr_areas[0]],
                                    [self.vr6_nw_id, self.ospf_wildcard_mask, self.vr_areas[2]]
                                ]
                            },
                            '4': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[8],  # VR9
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_lan_nw_ids[3], self.ospf_wildcard_mask, self.vr_areas[1]]
                                ]
                            },
                            '5': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[5],  # VR6
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.vr6_nw_id, self.ospf_wildcard_mask, self.vr_areas[2]]
                                ]
                            }
                          }

    def test_13_ConfSpAsAbrVerifySpAdvInterAreaRtsInDefaultAndNonDefaultSegments(self):
        self.configOspfOnVR()

        for segment in self.segments:
            self.deleteOspfInterface(self.app_b, segment)
            self.deleteAreas(self.app_b, segment)

        self.configOspf(self.app_b, segment=self.default_segment)
        for area in self.app_b_areas:
            self.addArea(self.app_b, segment=self.default_segment, area=area)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[2], segment=self.default_segment, area=self.app_b_areas[0])  # wan2
        self.addOspfInterface(self.app_b, self.ecvb_intfs[4], segment=self.default_segment, area=self.app_b_areas[1])  # lan1

        self.configOspf(self.app_b, segment=self.red_segment)
        for area in self.app_b_areas:
            self.addArea(self.app_b, segment=self.red_segment, area=area)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[5], segment=self.red_segment, area=self.app_b_areas[0])  # lan2
        self.addOspfInterface(self.app_b, self.ecvb_intfs[6], segment=self.red_segment, area=self.app_b_areas[1])  # lan3

        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.default_segment, neighbors=[self.vr_g1_ips[3], self.vr_g1_ips[6]]))
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.red_segment, neighbors=[self.vr_g1_ips[4], self.vr_g1_ips[8]]))
        time.sleep(30)

        self.step.genStep('Verify inter area ospf routes in all the configured vrs on the %s segment.' % self.default_segment)
        for data in self.exp_ia_rts_in_vrs_def_segment:
            self.verifyInterAreaRoutesInVr(data[0], data[1])

        self.step.genStep('Verify inter area ospf routes in all the configured vrs on the %s segment.' % self.red_segment)
        for data in self.exp_ia_rts_in_vrs_red_segment:
            self.verifyInterAreaRoutesInVr(data[0], data[1])

