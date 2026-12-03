import pytest
import time

from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_10_ospf_md5_auth_in_default_no_auth_in_non_default_segment
]
class TestOspfMd5AuthInDefaultNoAuthInNonDefaultSegment(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58404: Configure OSPF with MD5 auth in "default" & no auth in "non-default"; verify OSPF converges in both segments.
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
        self.auth_type = self.drive_data['ospf_auth_types'][2]
        self.md5_passwd = self.drive_data['md5_passwd'][0]
        self.md5_auth_key = self.drive_data['md5_auth_key'][0]
        self.segments = self.segments[:-1]  # using only Default and Red segments in this test case
        self.ospf_on_vr = {
                            '0': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[3],  # VR4
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, self.auth_type, self.md5_auth_key, self.md5_passwd, self.vr_intfs[0]]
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

    def test_10_OspfMd5AuthInDefaultNoAuthInNonDefaultSegment(self):
        self.configOspfOnVR()

        for segment in self.segments:
            self.deleteOspfInterface(self.app_b, segment)
            self.deleteAreas(self.app_b, segment)

        self.configOspf(self.app_b, segment=self.default_segment)
        self.addArea(self.app_b, segment=self.default_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[4], segment=self.default_segment, auth_type=self.auth_type, md5_pwd=self.md5_passwd, md5_key=self.md5_auth_key)  # lan1

        self.configOspf(self.app_b, segment=self.red_segment)
        self.addArea(self.app_b, segment=self.red_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[5], segment=self.red_segment)  # lan2

        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.default_segment, neighbors=[self.vr_g1_ips[3]]))
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.red_segment, neighbors=[self.vr_g1_ips[4]]))
        time.sleep(60)

        self.step.genStep('Verify that the appliance %s is learned routes from %s and redistributed the routes to the peer appliance %s on the %s segment.'
                          % (self.app_b['name'], self.def_seg_vr4['name'], self.app_a['name'], self.default_segment))
        self.verifyVrOspfRoutes(self.def_seg_vr4, [x.split('/')[0] for x in self.app_b_default_seg_static_rts])
        self.verifySpOspfRoutes(self.app_b, self.default_segment, self.exp_rts_in_app_b_def_seg)
        self.verifySpToSpOspfRedist(self.app_b, self.app_a, self.default_segment)

        self.step.genStep('Verify that the appliance %s is learned routes from %s and redistributed the routes to the peer appliance %s on the %s segment.'
                          % (self.app_b['name'], self.red_seg_vr5['name'], self.app_a['name'], self.red_segment))
        self.verifyVrOspfRoutes(self.red_seg_vr5, [x.split('/')[0] for x in self.app_b_red_seg_static_rts])
        self.verifySpOspfRoutes(self.app_b, self.red_segment, self.exp_rts_in_app_b_red_seg)
        self.verifySpToSpOspfRedist(self.app_b, self.app_a, self.red_segment)

