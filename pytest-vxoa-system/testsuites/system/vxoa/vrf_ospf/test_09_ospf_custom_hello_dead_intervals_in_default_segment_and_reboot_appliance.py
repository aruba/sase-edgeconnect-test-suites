import pytest
import time

from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_09_ospf_custom_hello_dead_intervals_in_default_segment_and_reboot_appliance
]
class TestOspfCustomHelloDeadIntervalsInDefaultSegmentAndRebootAppliance(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58403: Configure OSPF peer in "default" with custom intervals (hello:20; dead:80), and OSPF peer in "non-default" with default intervals;
    verify OSPF peers in both segments comes up fine & routes learned/redistributed appropriately.
    Reboot the appliance, and ensure OSPF peers comes up fine in all segments.
    Test bed: SQA_Auto_VRF6
    Default segment on lan1: On the appliance B default segment add 1 OSPF peer VR4.
    Red segment on lan2: On the appliance B red segment add 1 OSPF peer VR5.
    author: npadala
    """

    def init(self):
        self.vr_names = [self.tb_vrs[3], self.tb_vrs[4]]  # using VR4, VR5
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.exp_rts_in_app_b_def_seg = self.vr4_static_rts
        self.exp_rts_in_app_b_red_seg = self.vr5_static_rts
        self.def_seg_vr4 = self.vrs[0]
        self.red_seg_vr5 = self.vrs[1]
        self.hello_interval = 20
        self.dead_interval = 80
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
                                'router_id': self.vr_g1_ips[4],  # VR5
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_lan_nw_ids[2], self.ospf_wildcard_mask, self.ospf_area]
                                ]
                            }
                        }

    def test_09_OspfCustomHelloDeadIntervalsInDefaultSegmentAndRebootAppliance(self):
        self.configOspfOnVR()
        self.confHelloDeadIntervalsInVR(self.def_seg_vr4['vr_sess'], self.hello_interval, self.dead_interval)

        for segment in self.segments:
            self.deleteOspfInterface(self.app_b, segment)
            self.deleteAreas(self.app_b, segment)

        self.configOspf(self.app_b, segment=self.default_segment)
        self.addArea(self.app_b, segment=self.default_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[4], segment=self.default_segment, hello_interval=self.hello_interval, dead_interval=self.dead_interval)  # lan1

        self.configOspf(self.app_b, segment=self.red_segment)
        self.addArea(self.app_b, segment=self.red_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[5], segment=self.red_segment)  # lan2

        self.step.genStep('Verify that the appliance %s is learned routes from %s and redistributed the routes to the peer appliance %s on the %s segment.'
                          % (self.app_b['name'], self.def_seg_vr4['name'], self.app_a['name'], self.default_segment))
        self.__verifyDefaultSegOspfRtsAndRedist()

        self.step.genStep('Verify that the appliance %s is learned routes from %s and redistributed the routes to the peer appliance %s on the %s segment.'
                          % (self.app_b['name'], self.red_seg_vr5['name'], self.app_a['name'], self.red_segment))
        self.__verifyNonDefaultSegOspfRtsAndRedist()

        self.rebootAppliance(self.app_b_session, 60)
        self.app_b_session = self.allspsessions[1] = ApplianceSession(self.app_b)

        self.step.genStep('Verify after the appliance "%s" is able to learn and redistribute OSPF routes after reboot in the %s segment.' % (self.app_b['name'], self.default_segment))
        self.__verifyDefaultSegOspfRtsAndRedist()

        self.step.genStep('Verify after the appliance "%s" is able to learn and redistribute OSPF routes after reboot in the %s segment.' % (self.app_b['name'], self.red_segment))
        self.__verifyNonDefaultSegOspfRtsAndRedist()

    def __verifyDefaultSegOspfRtsAndRedist(self):
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.default_segment, neighbors=[self.vr_g1_ips[3]]))
        time.sleep(30)
        self.verifyVrOspfRoutes(self.def_seg_vr4, [x.split('/')[0] for x in self.app_b_default_seg_static_rts])
        self.verifySpOspfRoutes(self.app_b, self.default_segment, self.exp_rts_in_app_b_def_seg)
        self.verifySpToSpOspfRedist(self.app_b, self.app_a, self.default_segment)

    def __verifyNonDefaultSegOspfRtsAndRedist(self):
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.red_segment, neighbors=[self.vr_g1_ips[4]]))
        time.sleep(30)
        self.verifyVrOspfRoutes(self.red_seg_vr5, [x.split('/')[0] for x in self.app_b_red_seg_static_rts])
        self.verifySpOspfRoutes(self.app_b, self.red_segment, self.exp_rts_in_app_b_red_seg)
        self.verifySpToSpOspfRedist(self.app_b, self.app_a, self.red_segment)

    def tearDown(self):
        try:
            self.confHelloDeadIntervalsInVR(self.def_seg_vr4['vr_sess'])
            self.removeOspfOnVRs()
            for segment in self.segments:
                self.disableOspf(self.app_b, segment)
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
