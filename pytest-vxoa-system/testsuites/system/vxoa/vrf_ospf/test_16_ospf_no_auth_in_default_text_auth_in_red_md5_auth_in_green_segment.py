import pytest
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_16_ospf_no_auth_in_default_text_auth_in_red_md5_auth_in_green_segment
]
class TestOspfNoAuthInDefaultTextAuthInRedMd5AuthInGreenSegment(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58410: Configure OSPF with no auth in "default", using TEXT auth in "Red" and MD5-AUTH in "Green"; verify OSPF converges in all segments.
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
        self.def_seg_vr4 = self.vrs[0]
        self.red_seg_vr5 = self.vrs[1]
        self.green_seg_vr9 = self.vrs[2]
        self.auth_types = self.drive_data['ospf_auth_types']
        self.text_auth_passwd = self.drive_data['text_passwd'][0]
        self.md5_passwd = self.drive_data['md5_passwd'][0]
        self.md5_auth_key = self.drive_data['md5_auth_key'][0]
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
                                    [self.ospf_area, self.auth_types[1], self.text_auth_passwd, self.vr_intfs[0]]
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
                                    [self.ospf_area, self.auth_types[2], self.md5_auth_key, self.md5_passwd, self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_lan_nw_ids[3], self.ospf_wildcard_mask, self.ospf_area]
                                ]
                            }
                        }

    def test_16_OspfNoAuthInDefaultTextAuthInRedMd5AuthInGreenSegment(self):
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
        self.addOspfInterface(self.app_b, self.ecvb_intfs[5], segment=self.red_segment, auth_type=self.auth_types[1], auth_key=self.text_auth_passwd)  # lan2

        self.configOspf(self.app_b, segment=self.green_segment)
        self.addArea(self.app_b, segment=self.green_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[6], segment=self.green_segment, auth_type=self.auth_types[2], md5_pwd=self.md5_passwd, md5_key=self.md5_auth_key)  # lan3

        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.default_segment, neighbors=[self.vr_g1_ips[3]]))
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.red_segment, neighbors=[self.vr_g1_ips[4]]))
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.green_segment, neighbors=[self.vr_g1_ips[8]]))
        time.sleep(90)

        self.step.genStep('Verify that the appliance %s is learned routes from %s and redistributed the routes to the peer appliance %s on the %s segment.'
                          % (self.app_b['name'], self.def_seg_vr4['name'], self.app_a['name'], self.default_segment))
        self.__verifyOspfRoutesInDefaultSegment()

        self.step.genStep('Verify that the appliance %s is learned routes from %s and redistributed the routes to the peer appliance %s on the %s segment.'
                          % (self.app_b['name'], self.red_seg_vr5['name'], self.app_a['name'], self.red_segment))
        self.__verifyOspfRoutesInRedSegment()

        self.step.genStep('Verify that the appliance %s is learned routes from %s and redistributed the routes to the peer appliance %s on the %s segment.'
                          % (self.app_b['name'], self.green_seg_vr9['name'], self.app_a['name'], self.green_segment))
        self.__verifyOspfRoutesInGreenSegment()

    def __verifyOspfRoutesInDefaultSegment(self):
        self.verifyVrOspfRoutes(self.def_seg_vr4, [x.split('/')[0] for x in self.app_b_default_seg_static_rts])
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

    def tearDown(self):
        try:
            self.update_deployment_profile_vrf(self.app_b, interfaces=[self.drive_data['ecvb_interfaces'][-1]], vrfs=[self.red_segment])
            self.removeOspfOnVRs()
            for segment in self.segments:
                self.disableOspf(self.app_b, segment)
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


