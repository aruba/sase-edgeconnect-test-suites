import pytest
import time

from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_05_ospf_set_metric_in_default_and_non_default_and_change_metric_in_non_default
]
class TestOspfSetMetricInDefaultAndNonDefaultAndChangeMetricInNonDefault(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58399: Configure OSPF peer in each segment "default" & "non-default"; for "default" use OSPF route-map to redistributes routes with metric:70, and for "non-default" with metric of 80.
    Verify appliance redistributes routes to OSPF peer in "default" with metric of 70, and in "non-default" with metric of 80.
    Change Metric to 95 in "non-default"; verify appliance redistributes routes with metric of 95 to ospf peers in "non-default" segment.
    Test bed: SQA_Auto_VRF6
    Default segment on wan2 and lan1: On the appliance B default segment add 2 OSPF peers VR4 and VR7.
    Red segment on lan2 and lan3: On the appliance B red segment add 2 OSPF peers VR5 and VR9.
    author: npadala
    """

    def init(self):
        self.vr_names = [self.tb_vrs[3], self.tb_vrs[6], self.tb_vrs[4], self.tb_vrs[8]]  # using VR4, VR7, VR5 and VR9
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.exp_rts_in_app_b_def_seg = self.vr4_static_rts + self.vr7_static_rts
        self.exp_rts_in_app_b_red_seg = self.vr5_static_rts + self.vr9_static_rts
        self.def_seg_vr4 = self.vrs[0]
        self.def_seg_vr7 = self.vrs[1]
        self.red_seg_vr5 = self.vrs[2]
        self.red_seg_vr9 = self.vrs[3]
        self.default_seg_metric = '70'
        self.red_seg_metric = '80'
        self.org_maps_ospf_out = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_OSPF_OUT, self.app_b)
        self.segments = self.segments[:-1]  # using only Default and Red segments in this test case
        self.ospf_on_vr = {
                            '0': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[3],  # VR4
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
                                'router_id': self.vr_g1_ips[6],  # VR7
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

    def test_05_OspfSetMetricInDefaultAndNonDefaultAndChangeMetricInNonDefault(self):
        self.configOspfOnVR()

        for segment in self.segments:
            self.deleteOspfInterface(self.app_b, segment)
            self.deleteAreas(self.app_b, segment)

        self.configOspf(self.app_b, segment=self.default_segment)
        self.addArea(self.app_b, segment=self.default_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[4], segment=self.default_segment)  # lan1
        self.addOspfInterface(self.app_b, self.ecvb_intfs[2], segment=self.default_segment)  # wan2

        self.configOspf(self.app_b, segment=self.red_segment, redist_map=self.red_seg_ospf_rtmap)
        self.addArea(self.app_b, segment=self.red_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[5], segment=self.red_segment)  # lan2
        self.addOspfInterface(self.app_b, self.ecvb_intfs[6], segment=self.red_segment)  # lan3

        ospf_rtmap = copy.deepcopy(self.org_maps_ospf_out)
        ospf_rtmap[self.default_seg_ospf_rtmap]['prio']['65505']['set']['metric'] = self.default_seg_metric
        ospf_rtmap[self.red_seg_ospf_rtmap]['prio']['10']['set']['metric'] = self.red_seg_metric
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_OSPF_OUT, ospf_rtmap, self.app_b)

        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.default_segment, neighbors=[self.vr_g1_ips[3], self.vr_g1_ips[6]]))
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.red_segment, neighbors=[self.vr_g1_ips[4], self.vr_g1_ips[8]]))
        time.sleep(30)

        self.step.genStep('Verify appliance redistributes routes to OSPF peer in %s segment with metric of %s.' % (self.default_segment, self.default_seg_metric))
        self.__verifyMetricInDefaultSegment()

        self.step.genStep('Verify appliance redistributes routes to OSPF peer in %s segment with metric of %s.' % (self.red_segment, self.red_seg_metric))
        self.__verifyMetricInRedSegment()

        self.red_seg_metric = '95'
        self.step.genStep('Change metric to %s in %s segment and verify appliance redistributes routes to OSPF peer with metric of %s.' % (self.red_seg_metric, self.red_segment, self.red_seg_metric))
        ospf_rtmap[self.red_seg_ospf_rtmap]['prio']['10']['set']['metric'] = self.red_seg_metric
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_OSPF_OUT, ospf_rtmap, self.app_b)
        time.sleep(30)
        self.__verifyMetricInRedSegment()

        self.step.genStep('Verify there is no change in appliance redistributed routes to OSPF in %s segment after changing metric in %s segment.' % (self.default_segment, self.red_segment))
        self.__verifyMetricInDefaultSegment()

    def __verifyMetricInDefaultSegment(self):
        ospf_routes_in_vr4 = self.getVrOspfRoutes(self.def_seg_vr4['vr_sess'], full_details=True)
        ospf_routes_in_vr7 = self.getVrOspfRoutes(self.def_seg_vr7['vr_sess'], full_details=True)
        app_b_def_seg_static_rts = [x.split('/')[0] for x in self.app_b_default_seg_static_rts]
        vr4_ospf_rts_with_exp_metric = [x for x in ospf_routes_in_vr4 if x['prefix'] in app_b_def_seg_static_rts and x['metric'] == self.default_seg_metric]
        assert_equal(len(vr4_ospf_rts_with_exp_metric), len(app_b_def_seg_static_rts), 'Metric %s is not set for the routes in %s segment.' % (self.default_seg_metric, self.default_segment))
        vr7_ospf_rts_with_exp_metric = [x for x in ospf_routes_in_vr7 if x['prefix'] in app_b_def_seg_static_rts and x['metric'] == self.default_seg_metric]
        assert_equal(len(vr7_ospf_rts_with_exp_metric), len(app_b_def_seg_static_rts), 'Metric %s is not set for the routes in %s segment.' % (self.default_seg_metric, self.default_segment))


    def __verifyMetricInRedSegment(self):
        ospf_routes_in_vr5 = self.getVrOspfRoutes(self.red_seg_vr5['vr_sess'], full_details=True)
        ospf_routes_in_vr9 = self.getVrOspfRoutes(self.red_seg_vr9['vr_sess'], full_details=True)
        app_b_red_seg_static_rts = [x.split('/')[0] for x in self.app_b_red_seg_static_rts]
        vr5_ospf_rts_with_exp_metric = [x for x in ospf_routes_in_vr5 if x['prefix'] in app_b_red_seg_static_rts and x['metric'] == self.red_seg_metric]
        assert_equal(len(vr5_ospf_rts_with_exp_metric), len(app_b_red_seg_static_rts), 'Metric %s is not set for the routes in %s segment.' % (self.red_seg_metric, self.red_segment))
        vr9_ospf_rts_with_exp_metric = [x for x in ospf_routes_in_vr9 if x['prefix'] in app_b_red_seg_static_rts and x['metric'] == self.red_seg_metric]
        assert_equal(len(vr9_ospf_rts_with_exp_metric), len(app_b_red_seg_static_rts), 'Metric %s is not set for the routes in %s segment.' % (self.red_seg_metric, self.red_segment))

    def tearDown(self):
        try:
            appliancePostBySp(RestURL.ROUTE_REDIST_MAP_OSPF_OUT, self.org_maps_ospf_out, self.app_b)
            self.removeOspfOnVRs()
            for segment in self.segments:
                self.disableOspf(self.app_b, segment)
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

