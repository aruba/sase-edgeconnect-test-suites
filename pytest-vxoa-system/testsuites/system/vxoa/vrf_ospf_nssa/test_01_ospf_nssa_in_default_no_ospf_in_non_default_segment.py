import lab_credentials
import pytest
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_01_ospf_nssa_in_default_no_ospf_in_non_default_segment
]
class TestOspfNssaInDefaultNoOspfInNonDefaultSegment(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58863: Configure OSPF NSSA area in Default segment and disable OSPF in non-default segment. Verify it works fine.
    Test bed: SQA_Auto_VRF6.
    Appliance B: Default Segment - lan0, lan1; Red Segment - lan2, lan3
    Appliance B, VR7 : OSPF Area 1, NSSA on wan2
    VR7, VR8: BGP
    Appliance B, VR4: OSPF Area 0
    author: npadala
    """

    def init(self):
        self.vr_names = [self.tb_vrs[3], self.tb_vrs[6], self.tb_vrs[7]]   # using VR4,VR7, VR8
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr4 = self.vrs[0]
        self.vr7 = self.vrs[1]
        self.vr8 = self.vrs[2]
        self.ospf_nssa_area = 1
        self.app_b_default_seg_static_rts = [x.split('/')[0] for x in self.app_b_default_seg_static_rts]
        self.exp_ospf_rts_in_vr4 = self.app_b_default_seg_static_rts + self.vr7_lo_ips + self.vr8_lo_ips
        self.exp_ospf_rts_in_app_b = self.vr4_lo_ips + self.vr7_lo_ips + self.vr8_lo_ips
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
                                'router_id': self.vr_g1_ips[6],     # VR7
                                'redistribute': [['connected'],
                                                 ['static'],
                                                 ['bgp 100']],
                                'auth': [
                                    [self.ospf_nssa_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_wan_nw_ids[2], self.ospf_wildcard_mask, self.ospf_nssa_area]
                                ],
                                'nssa': [
                                    [self.ospf_nssa_area]
                                ]
                            },
                          }

    def test_01_OspfNssaInDefaultNoOspfInNonDefaultSegment(self):
        self.configBgpOnVR(self.vr7, self.vr_g1_ips[7], redist_internal=True)  # BGP VR7 & VR8
        self.configBgpOnVR(self.vr8, self.vr_g2_ips[6])   # BGP VR8 & VR7
        self.configOspfOnVR()

        self.disableOspf(self.app_b, segment=self.red_segment)
        self.deleteOspfInterface(self.app_b, segment=self.default_segment)
        self.deleteAreas(self.app_b, segment=self.default_segment)

        self.configOspf(self.app_b, segment=self.default_segment)
        self.addArea(self.app_b, segment=self.default_segment, area=('0.0.0.0'))
        self.addArea(self.app_b, segment=self.default_segment, area=(lab_credentials.get('ip_0001')), area_type=1, redist=True, summary=True, trans_role=1)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[2], segment=self.default_segment, area=(lab_credentials.get('ip_0001')))  # wan2
        self.addOspfInterface(self.app_b, self.ecvb_intfs[4], segment=self.default_segment, area=('0.0.0.0'))  # lan1

        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.default_segment, neighbors=[self.vr_g1_ips[6], self.vr_g1_ips[3]]))  # VR7, VR4
        time.sleep(30)

        vr7_ospf_routes = self.getVrOspfRoutes(self.vr7['vr_sess'], full_details=True)
        prefixes = [x['prefix'] for x in vr7_ospf_routes]
        ospf_nssa_ext_type_2_rts = [x['prefix'] for x in vr7_ospf_routes if x['code'] == 'N2']
        ospf_inter_area_rts = [x['prefix'] for x in vr7_ospf_routes if x['code'] == 'IA']

        self.step.genStep('Verify inter area route %s is redistributed from the appliance %s to %s with in NSSA area.' % (self.ecvb_lan_nw_ids[1], self.app_b['name'], self.vr7['name']))
        assert_true(self.ecvb_lan_nw_ids[1] in ospf_inter_area_rts, 'OSPF Inter Area route %s is missing on %s' % (self.ecvb_lan_nw_ids[1], self.vr7['name']))

        self.step.genStep("Verify appliance %s redistributes it's static routes %s as LSA type 7 to %s with in NSSA area." % (self.app_b['name'], self.app_b_default_seg_static_rts, self.vr7['name']))
        assert_true(all([True if x in ospf_nssa_ext_type_2_rts else False for x in self.app_b_default_seg_static_rts]), 'Expected NSSA OSPF routes %s are missing on %s.' % (self.app_b_default_seg_static_rts, self.vr7['name']))

        self.step.genStep("Verify appliance %s blocks routes %s from %s to %s in NSSA area." % (self.app_b['name'], self.vr4_lo_ips, self.vr4['name'], self.vr7['name']))
        assert_false(all([True if x in prefixes else False for x in self.vr4_lo_ips]), 'one or more rts from %s are redistributed to %s from the appliance %s.' % (self.vr4_lo_ips, self.vr7['name'], self.app_b['name']))

        vr4_ospf_routes = self.getVrOspfRoutes(self.vr4['vr_sess'], full_details=True)
        ospf_ext_type_2_rts = [x['prefix'] for x in vr4_ospf_routes if x['code'] == 'E2']
        ospf_inter_area_rts = [x['prefix'] for x in vr4_ospf_routes if x['code'] == 'IA']

        self.step.genStep('Verify inter area route %s is redistributed from the appliance %s to %s outside the NSSA area.' % (self.ecvb_wan_nw_ids[2], self.app_b['name'], self.vr4['name']))
        assert_true(self.ecvb_wan_nw_ids[2] in ospf_inter_area_rts, 'OSPF Inter Area route %s is missing on %s' % (self.ecvb_wan_nw_ids[2], self.vr4['name']))

        self.step.genStep("Verify appliance %s redistributes it's static routes and %s routes %s as LSA type 5 to %s outside the NSSA area." % (self.app_b['name'], self.vr7['name'], self.exp_ospf_rts_in_vr4, self.vr4['name']))
        assert_true(all([True if x in ospf_ext_type_2_rts else False for x in self.exp_ospf_rts_in_vr4]), 'Expected OSPF routes %s are missing on %s.' % (self.exp_ospf_rts_in_vr4, self.vr4['name']))

        self.step.genStep("Verify appliance %s learned routes %s from %s and %s." % (self.app_b['name'], self.exp_ospf_rts_in_app_b, self.vr7['name'], self.vr4['name']))
        app_b_ospf_rts = self.getSpOspfRoutes(self.app_b, segment=self.default_segment)
        prefixes = [x.split('/')[0] for x in app_b_ospf_rts]
        assert_true(all([True if x in prefixes else False for x in self.exp_ospf_rts_in_app_b]), 'One or more expected OSPF routes from %s are missing on %s.' % (self.exp_ospf_rts_in_app_b, self.app_b['name']))
        self.verifySpToSpOspfRedist(self.app_b, self.app_a)

        self.step.genStep('Verify that there are no ospf routes in %s segment.' % self.red_segment)
        app_b_ospf_rts_red_seg = self.getSpOspfRoutes(self.app_b, segment=self.red_segment)
        assert_equal(len(app_b_ospf_rts_red_seg), 0, 'Expected no.of ospf routes in %s segment are 0 but actual no.of routes are %s.' % (self.red_segment, len(app_b_ospf_rts_red_seg)))
        self.verifySpToSpOspfRedist(self.app_b, self.app_a, segment=self.red_segment)

    def tearDown(self):
        try:
            self.removeOspfOnVRs()
            removeVRBGPOSPF(self.vr7['vr_sess'], rm_type='bgp')
            removeVRBGPOSPF(self.vr8['vr_sess'], rm_type='bgp')
            self.disableOspf(self.app_b, segment=self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)