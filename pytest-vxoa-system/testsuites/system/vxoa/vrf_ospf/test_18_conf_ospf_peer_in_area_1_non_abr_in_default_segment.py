import lab_credentials
import pytest
import time

from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_18_conf_ospf_peer_in_area_1_non_abr_in_default_segment
]
class TestConfOspfPeerInArea1NonAbrInDefaultSegment(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-59128: Configure OSPF peer in area 1 as non abr in "default" segment & verify appliance learns/redistributes routes to & from these peers in default segment.
    Test bed: SQA_Auto_VRF6
    Default segment on lan1: On the appliance B default segment add peer VR4 in area 1 as non abr.
    author: npadala
    """

    def init(self):
        self.vr_names = [self.tb_vrs[3]]   # using VR4
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.exp_rts_in_app_b_def_seg = self.vr4_static_rts
        self.def_seg_vr4 = self.vrs[0]
        self.segments = self.segments[:1]  # using only Default in this test case
        self.vr_ospf_area = 1
        self.sp_ospf_area = (lab_credentials.get('ip_0001'))
        self.ospf_on_vr = {
                            '0': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[3],     # VR4
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.vr_ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_lan_nw_ids[1], self.ospf_wildcard_mask, self.vr_ospf_area]
                                ]
                            }
                          }

    def test_18_ConfOspfPeerInArea1NonAbrInDefaultSegment(self):
        self.configOspfOnVR()

        for segment in self.segments:
            self.deleteOspfInterface(self.app_b, segment)
            self.deleteAreas(self.app_b, segment)

        self.configOspf(self.app_b, segment=self.default_segment)
        self.addArea(self.app_b, area=self.sp_ospf_area, segment=self.default_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[4], segment=self.default_segment, area=self.sp_ospf_area)  # lan1

        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.default_segment, neighbors=[self.vr_g1_ips[3]]))
        time.sleep(30)

        self.step.genStep('Verify that the appliance %s is learned routes from the VR %s, redistributed the routes to the peer appliance %s on the %s segment.'
                          % (self.app_b['name'], self.def_seg_vr4['name'], self.app_a['name'], self.default_segment))
        self.verifyVrOspfRoutes(self.def_seg_vr4, [x.split('/')[0] for x in self.app_b_default_seg_static_rts])
        self.verifySpOspfRoutes(self.app_b, self.default_segment, self.exp_rts_in_app_b_def_seg)
        self.verifySpToSpOspfRedist(self.app_b, self.app_a, self.default_segment)

    def tearDown(self):
        try:
            self.removeOspfOnVRs()
            for segment in self.segments:
                self.disableOspf(self.app_b, segment)
        except Exception as error:
            self.step.genWarning("Exception: %s" % error)

