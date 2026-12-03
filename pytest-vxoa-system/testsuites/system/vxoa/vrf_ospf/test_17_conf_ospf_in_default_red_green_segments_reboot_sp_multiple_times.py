import pytest
import time

from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_17_conf_ospf_in_default_red_green_segments_reboot_sp_multiple_times
]
class TestConfOspfInDefaultRedGreenSegmentsRebootSpMultipleTimes(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58411: Configure ospf peers in "default', segment Red, segment Green; verify routes are learned & redistributed from these peers in each segment & subshared appropriately.
    Reboot the appliance multiple times, and verify all peers comes up fine in each segment.
    Test bed: SQA_Auto_VRF6, Appliance B
    Default segment on lan1
    Red segment on lan2
    Green segment on lan3
    author: npadala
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
        self.reboot_cnt = 2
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
            },
            '2': {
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

    def test_17_ConfOspfInDefaultRedGreenSegmentsRebootSpMultipleTimes(self):
        self.update_deployment_profile_vrf(self.app_b, interfaces=[self.drive_data['ecvb_interfaces'][-1]], vrfs=[self.green_segment])

        self.configOspfOnVR()

        for segment in self.segments:
            self.deleteOspfInterface(self.app_b, segment)
            self.deleteAreas(self.app_b, segment)

        self.configOspf(self.app_b, segment=self.default_segment)
        self.addArea(self.app_b, segment=self.default_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[4], segment=self.default_segment)  # lan1

        self.configOspf(self.app_b, segment=self.red_segment)
        self.addArea(self.app_b, segment=self.red_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[5], segment=self.red_segment)  # lan2

        self.configOspf(self.app_b, segment=self.green_segment)
        self.addArea(self.app_b, segment=self.green_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[6], segment=self.green_segment)  # lan3

        self.__waitForNeighborsUp()

        self.step.genStep('Verify that the appliance %s is learned routes from %s and redistributed the routes to the peer appliance %s on the %s segment.'
                          % (self.app_b['name'], self.default_seg_vr4['name'], self.app_a['name'], self.default_segment))
        self.__verifyOspfRoutesInDefaultSegment()

        self.step.genStep('Verify that the appliance %s is learned routes from %s and redistributed the routes to the peer appliance %s on the %s segment.'
                          % (self.app_b['name'], self.red_seg_vr5['name'], self.app_a['name'], self.red_segment))
        self.__verifyOspfRoutesInRedSegment()

        self.step.genStep('Verify that the appliance %s is learned routes from %s and redistributed the routes to the peer appliance %s on the %s segment.'
                          % (self.app_b['name'], self.green_seg_vr9['name'], self.app_a['name'], self.green_segment))
        self.__verifyOspfRoutesInGreenSegment()

        self.step.genStep('Reboot the appliance %s for %s times.' % (self.app_b['name'], self.reboot_cnt))
        for cnt in range(1, self.reboot_cnt+1):
            self.step.genInfo('Reboot count: %s' % cnt)
            self.rebootAppliance(self.app_b_session, 60)
            self.app_b_session = self.allspsessions[1] = ApplianceSession(self.app_b)

        self.step.genStep('Verify all peers comes up fine in each segment, learns & redistributes OSPF routes after rebooting the appliance %s for %s times.' % (self.app_b['name'], self.reboot_cnt))
        self.__waitForNeighborsUp()
        self.__verifyOspfRoutesInDefaultSegment()
        self.__verifyOspfRoutesInRedSegment()
        self.__verifyOspfRoutesInGreenSegment()

    def __verifyOspfRoutesInDefaultSegment(self):
        self.verifyVrOspfRoutes(self.default_seg_vr4, [x.split('/')[0] for x in self.app_b_default_seg_static_rts])
        self.verifySpOspfRoutes(self.app_b, self.default_segment, self.exp_rts_in_default_seg)
        self.verifySpToSpOspfRedist(self.app_b, self.app_a, self.default_segment)

    def __verifyOspfRoutesInRedSegment(self):
        self.verifyVrOspfRoutes(self.red_seg_vr5, [x.split('/')[0] for x in self.app_b_red_seg_static_rts])
        self.verifySpOspfRoutes(self.app_b, self.red_segment, self.exp_rts_in_red_seg)
        self.verifySpToSpOspfRedist(self.app_b, self.app_a, self.red_segment)

    def __verifyOspfRoutesInGreenSegment(self):
        self.verifyVrOspfRoutes(self.green_seg_vr9, [x.split('/')[0] for x in self.app_b_green_seg_static_rts])
        self.verifySpOspfRoutes(self.app_b, self.green_segment, self.exp_rts_in_green_seg)
        self.verifySpToSpOspfRedist(self.app_b, self.app_a, self.green_segment)

    def __waitForNeighborsUp(self):
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.default_segment, neighbors=[self.vr_g1_ips[3]]))
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.red_segment, neighbors=[self.vr_g1_ips[4]]))
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.green_segment, neighbors=[self.vr_g1_ips[8]]))
        time.sleep(90)

    def tearDown(self):
        try:
            self.update_deployment_profile_vrf(self.app_b, interfaces=[self.drive_data['ecvb_interfaces'][-1]], vrfs=[self.red_segment])
            self.removeOspfOnVRs()
            for segment in self.segments:
                self.disableOspf(self.app_b, segment)
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

