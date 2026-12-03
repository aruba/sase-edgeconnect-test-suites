import pytest
import time

from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_03_conf_ospf_in_non_default_segment_and_then_disable_and_re_enable
]
class TestConfOspfInNonDefaultSegmentAndThenDisableAndReEnable(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58397: Disable OSPF in "default" and enable it in "non-default" segment;
    verify appliance learns/redistributes routes to & from OSPF peer in "non-default" segment.
    Now disable OSPF in "non-default" segment; verify all OSPF learned routes are removed from routes & subnet share.
    Re-enable OSPF in "non-default" and verify.
    Test bed: SQA_Auto_VRF6
    Red segment on lan2 and lan3: On the appliance B red segment add 2 OSPF peers VR5 and VR9.
    author: npadala
    """

    def init(self):
        self.vr_names = [self.tb_vrs[4], self.tb_vrs[8]]  # using VR5 and VR9
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.exp_rts_in_app_b_red_seg = self.vr5_static_rts + self.vr9_static_rts
        self.red_seg_vr5 = self.vrs[0]
        self.red_seg_vr9 = self.vrs[1]
        self.segments = self.segments[:-1]  # using only Default and Red segments in this test case
        self.ospf_on_vr = {
                            '0': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[4],  # VR5
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_lan_nw_ids[2], self.ospf_wildcard_mask, self.ospf_area]
                                ]
                            },
                            '1': {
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

    def test_03_ConfOspfInNonDefaultSegmentAndThenDisableAndReEnable(self):
        self.configOspfOnVR()
        self.disableOspf(self.app_b, self.default_segment, del_areas_intf=False)

        self.deleteOspfInterface(self.app_b, self.red_segment)
        self.deleteAreas(self.app_b, self.red_segment)
        self.configOspf(self.app_b, segment=self.red_segment)
        self.addArea(self.app_b, segment=self.red_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[5], segment=self.red_segment)  # lan2
        self.addOspfInterface(self.app_b, self.ecvb_intfs[6], segment=self.red_segment)  # lan3

        self.step.genStep('Verify that the appliance %s is learned routes from the VRs %s and %s, redistributed the routes to the peer appliance %s on the %s segment.'
                          % (self.app_b['name'], self.red_seg_vr5['name'], self.red_seg_vr9['name'], self.app_a['name'], self.red_segment))
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.red_segment, neighbors=[self.vr_g1_ips[4], self.vr_g1_ips[8]]))
        time.sleep(30)
        self.verifyVrOspfRoutes(self.red_seg_vr5, [x.split('/')[0] for x in self.app_b_red_seg_static_rts])
        self.verifyVrOspfRoutes(self.red_seg_vr9, [x.split('/')[0] for x in self.app_b_red_seg_static_rts])
        self.verifySpOspfRoutes(self.app_b, self.red_segment, self.exp_rts_in_app_b_red_seg)
        self.verifySpToSpOspfRedist(self.app_b, self.app_a, self.red_segment)

        self.step.genStep('Disable OSPF and verify all OSPF learned routes are removed from routes & subnet share on the %s segment.' % self.red_segment)
        self.disableOspf(self.app_b, self.red_segment, del_areas_intf=False)
        time.sleep(60)
        sp_red_seg_ospf_rts = self.getSpOspfRoutes(self.app_b, segment=self.red_segment)
        assert_equal(len(sp_red_seg_ospf_rts), 0)
        vr5_red_seg_ospf_rts = self.getVrOspfRoutes(self.red_seg_vr5['vr_sess'])
        assert_equal(len(vr5_red_seg_ospf_rts), 0)
        vr9_red_seg_ospf_rts = self.getVrOspfRoutes(self.red_seg_vr9['vr_sess'])
        assert_equal(len(vr9_red_seg_ospf_rts), 0)
        self.verifySpToSpOspfRedist(self.app_b, self.app_a, self.red_segment)

        self.step.genStep('Re-enable OSPF and verify all OSPF learned routes are reinstalled in routes table & subnet share on the %s segment.' % self.red_segment)
        red_seg_ospf_conf_data = self.getOspfconfig(self.app_b, self.red_segment)
        self.configOspf(self.app_b, self.red_segment, red_seg_ospf_conf_data['redistMapToOSPF'], red_seg_ospf_conf_data['routerId'])
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.red_segment, neighbors=[self.vr_g1_ips[4], self.vr_g1_ips[8]]))
        time.sleep(30)
        self.verifyVrOspfRoutes(self.red_seg_vr5, [x.split('/')[0] for x in self.app_b_red_seg_static_rts])
        self.verifyVrOspfRoutes(self.red_seg_vr9, [x.split('/')[0] for x in self.app_b_red_seg_static_rts])
        self.verifySpOspfRoutes(self.app_b, self.red_segment, self.exp_rts_in_app_b_red_seg)
        self.verifySpToSpOspfRedist(self.app_b, self.app_a, self.red_segment)

