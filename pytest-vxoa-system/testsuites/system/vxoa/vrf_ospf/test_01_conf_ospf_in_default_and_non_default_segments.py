import pytest
import time

from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_01_conf_ospf_in_default_and_non_default_segments
]
class TestConfOspfInDefaultAndNonDefaultSegments(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58395: Configure OSPF peer in "default" and "non-default" segments & verify appliance learns/redistributes routes to & from these peers in their respected segments.
    Test bed: SQA_Auto_VRF6
    Default segment on wan2 and lan1: On the appliance B default segment add 2 OSPF peers VR4 and VR7.
    Red segment on lan2 and lan3: On the appliance B red segment add 2 OSPF peers VR5 and VR9.
    author: npadala
    """

    def init(self):
        self.vr_names = [self.tb_vrs[3], self.tb_vrs[6], self.tb_vrs[4], self.tb_vrs[8]]   # using VR4, VR7, VR5 and VR9
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.exp_rts_in_app_b_def_seg = self.vr4_static_rts + self.vr7_static_rts
        self.exp_rts_in_app_b_red_seg = self.vr5_static_rts + self.vr9_static_rts
        self.def_seg_vr4 = self.vrs[0]
        self.def_seg_vr7 = self.vrs[1]
        self.red_seg_vr5 = self.vrs[2]
        self.red_seg_vr9 = self.vrs[3]
        self.segments = self.segments[:-1]  # using only Default and Red segments in this test case
        self.ospf_on_vr = {
                            '0': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[3],     # VR4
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
                                'router_id': self.vr_g1_ips[6],   # VR7
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_wan_nw_ids[2], self.ospf_wildcard_mask, self.ospf_area]
                                ]
                            },
                            '2': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[4],   # VR5
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_lan_nw_ids[2], self.ospf_wildcard_mask, self.ospf_area]
                                ]
                            },
                            '3': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[8],  # VR9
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

    def test_01_ConfOspfInDefaultAndNonDefaultSegments(self):
        self.configOspfOnVR()

        for segment in self.segments:
            self.deleteOspfInterface(self.app_b, segment)
            self.deleteAreas(self.app_b, segment)

        self.configOspf(self.app_b, segment=self.default_segment)
        self.addArea(self.app_b, segment=self.default_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[4], segment=self.default_segment)  # lan1
        self.addOspfInterface(self.app_b, self.ecvb_intfs[2], segment=self.default_segment)  # wan2

        self.configOspf(self.app_b, segment=self.red_segment)
        self.addArea(self.app_b, segment=self.red_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[5], segment=self.red_segment)  # lan2
        self.addOspfInterface(self.app_b, self.ecvb_intfs[6], segment=self.red_segment)  # lan3

        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.default_segment, neighbors=[self.vr_g1_ips[3], self.vr_g1_ips[6]]))
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.red_segment, neighbors=[self.vr_g1_ips[4], self.vr_g1_ips[8]]))
        time.sleep(30)

        self.step.genStep('Verify that the appliance %s is learned routes from the VRs %s and %s, redistributed the routes to the peer appliance %s on the %s segment.'
                          % (self.app_b['name'], self.def_seg_vr4['name'], self.def_seg_vr7['name'], self.app_a['name'], self.default_segment))
        self.verifyVrOspfRoutes(self.def_seg_vr4, [x.split('/')[0] for x in self.app_b_default_seg_static_rts])
        self.verifyVrOspfRoutes(self.def_seg_vr7, [x.split('/')[0] for x in self.app_b_default_seg_static_rts])
        self.verifySpOspfRoutes(self.app_b, self.default_segment, self.exp_rts_in_app_b_def_seg)
        self.verifySpToSpOspfRedist(self.app_b, self.app_a, self.default_segment)

        self.step.genStep('Verify that the appliance %s is learned routes from the VRs %s and %s, redistributed the routes to the peer appliance %s on the %s segment.'
                          % (self.app_b['name'], self.red_seg_vr5['name'], self.red_seg_vr9['name'], self.app_a['name'], self.red_segment))
        self.verifyVrOspfRoutes(self.red_seg_vr5, [x.split('/')[0] for x in self.app_b_red_seg_static_rts])
        self.verifyVrOspfRoutes(self.red_seg_vr9, [x.split('/')[0] for x in self.app_b_red_seg_static_rts])
        self.verifySpOspfRoutes(self.app_b, self.red_segment, self.exp_rts_in_app_b_red_seg)
        self.verifySpToSpOspfRedist(self.app_b, self.app_a, self.red_segment)

        self.step.genStep('Verify that the routes from the VR which is in %s segment are not learned in the appliance in %s segment.' % (self.default_segment, self.red_segment))
        sp_red_seg_rts = self.getSpOspfRoutes(self.app_b, segment=self.red_segment)
        assert_false(any([True if x in sp_red_seg_rts else False for x in self.exp_rts_in_app_b_def_seg]))

        self.step.genStep('Verify that the routes from the VR which is in %s segment are not learned in the appliance in %s segment.' % (self.red_segment, self.default_segment))
        sp_def_seg_rts = self.getSpOspfRoutes(self.app_b, segment=self.default_segment)
        assert_false(any([True if x in sp_def_seg_rts else False for x in self.exp_rts_in_app_b_red_seg]))

