import lab_credentials
import pytest
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_02_no_ospf_in_default_ospf_nssa_in_non_default_segment
]
class TestNoOspfInDefaultOspfNssaInNonDefaultSegment(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58864: Disable OSPF in Default segment and configure OSPF NSSA area in non-default segment. Verify it works fine.
    Appliance B: Default Segment - lan0, lan1; Red Segment - lan2, lan3
    Appliance B, VR5 : OSPF Area 1, NSSA
    VR5, VR6: BGP
    Appliance B, VR9: OSPF Area 0
    VR9, VR10: RIP
    author: npadala
    """

    def init(self):
        self.vr_names = [self.tb_vrs[4], self.tb_vrs[5], self.tb_vrs[8], self.tb_vrs[9]]   # using VR5, VR6, VR9 and VR10
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr5 = self.vrs[0]
        self.vr6 = self.vrs[1]
        self.vr9 = self.vrs[2]
        self.vr10 = self.vrs[3]
        self.vr9_lo_nws = ['.'.join([x.split('.')[0], '0', '0', '0']) for x in self.vr9_lo_ips]
        self.vr10_lo_nws = ['.'.join([x.split('.')[0], '0', '0', '0']) for x in self.vr10_lo_ips]
        self.vr9_lo_nws.insert(0, self.ecvb_lan_ips[3])
        self.vr10_lo_nws.insert(0, self.ecvb_lan_ips[3])
        self.ospf_nssa_area = 1
        self.app_b_red_seg_static_rts = [x.split('/')[0] for x in self.app_b_red_seg_static_rts]
        self.vr9_vr10_lo_ips = self.vr9_lo_ips +  self.vr10_lo_ips
        self.exp_ospf_rts_in_vr9 = self.app_b_red_seg_static_rts + self.vr5_lo_ips +  self.vr6_lo_ips
        self.exp_ospf_rts_in_app_b = self.vr5_lo_ips +  self.vr6_lo_ips + self.vr9_lo_ips + self.vr10_lo_nws[1:]
        self.ospf_on_vr = {
                            '0': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[4],     # VR5
                                'redistribute': [['connected'],
                                                 ['static'],
                                                 ['bgp 100']],
                                'auth': [
                                    [self.ospf_nssa_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_lan_nw_ids[2], self.ospf_wildcard_mask, self.ospf_nssa_area]
                                ],
                                'nssa': [
                                    [self.ospf_nssa_area]
                                ]
                            },
                            '2': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[8],   # VR9
                                'redistribute': [['connected'],
                                                 ['static'],
                                                 ['rip']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_lan_nw_ids[3], self.ospf_wildcard_mask, self.ospf_area]
                                ]
                            },
                          }

    def test_02_NoOspfInDefaultOspfNssaInNonDefaultSegment(self):
        self.configBgpOnVR(self.vr5, self.vr_g1_ips[5], redist_internal=True)  # BGP VR5 & VR6
        self.configBgpOnVR(self.vr6, self.vr_g2_ips[4])   # BGP VR6 & VR5
        configVRRIP(self.vr9['vr_sess'], self.vr9_lo_nws, 2)  # RIP VR9 & VR10
        configVRRIP(self.vr10['vr_sess'], self.vr10_lo_nws, 2)  # RIP VR10 & VR9
        self.configOspfOnVR()

        self.disableOspf(self.app_b, segment=self.default_segment)
        self.deleteOspfInterface(self.app_b, segment=self.red_segment)
        self.deleteAreas(self.app_b, segment=self.red_segment)

        self.configOspf(self.app_b, segment=self.red_segment)
        self.addArea(self.app_b, area=('0.0.0.0'), segment=self.red_segment)
        self.addArea(self.app_b, area=(lab_credentials.get('ip_0001')), segment=self.red_segment, area_type=1, redist=True, summary=True, trans_role=1)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[5], segment=self.red_segment, area=(lab_credentials.get('ip_0001')))  # lan2
        self.addOspfInterface(self.app_b, self.ecvb_intfs[6], segment=self.red_segment, area=('0.0.0.0'))  # lan3

        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.red_segment, neighbors=[self.vr_g1_ips[4], self.vr_g1_ips[8]]))  # VR5, VR9
        time.sleep(30)

        vr5_ospf_routes = self.getVrOspfRoutes(self.vr5['vr_sess'], full_details=True)
        prefixes = [x['prefix'] for x in vr5_ospf_routes]
        ospf_nssa_ext_type_2_rts = [x['prefix'] for x in vr5_ospf_routes if x['code'] == 'N2']
        ospf_inter_area_rts = [x['prefix'] for x in vr5_ospf_routes if x['code'] == 'IA']

        self.step.genStep('Verify inter area route %s is redistributed from the appliance %s to %s with in NSSA area.' % (self.ecvb_lan_nw_ids[3], self.app_b['name'], self.vr5['name']))
        assert_true(self.ecvb_lan_nw_ids[3] in ospf_inter_area_rts, 'OSPF Inter Area route %s is missing on %s' % (self.ecvb_lan_nw_ids[3], self.vr5['name']))

        self.step.genStep("Verify appliance %s redistributes it's static routes %s as LSA type 7 to %s with in NSSA area." % (self.app_b['name'], self.app_b_red_seg_static_rts, self.vr5['name']))
        assert_true(all([True if x in ospf_nssa_ext_type_2_rts else False for x in self.app_b_red_seg_static_rts]), 'Expected NSSA OSPF routes %s are missing on %s.' % (self.app_b_red_seg_static_rts, self.vr5['name']))

        self.step.genStep("Verify appliance %s blocks routes %s from %s to %s in NSSA area." % (self.app_b['name'], self.vr9_vr10_lo_ips, self.vr9['name'], self.vr5['name']))
        assert_false(all([True if x in prefixes else False for x in self.vr9_vr10_lo_ips]), 'one or more rts from %s are redistributed to %s from the appliance %s.' % (self.vr9_vr10_lo_ips, self.vr5['name'], self.app_b['name']))

        vr9_ospf_routes = self.getVrOspfRoutes(self.vr9['vr_sess'], full_details=True)
        ospf_ext_type_2_rts = [x['prefix'] for x in vr9_ospf_routes if x['code'] == 'E2']
        ospf_inter_area_rts = [x['prefix'] for x in vr9_ospf_routes if x['code'] == 'IA']

        self.step.genStep('Verify inter area route %s is redistributed from the appliance %s to %s outside the NSSA area.' % (self.ecvb_lan_nw_ids[2], self.app_b['name'], self.vr9['name']))
        assert_true(self.ecvb_lan_nw_ids[2] in ospf_inter_area_rts, 'OSPF Inter Area route %s is missing on %s' % (self.ecvb_lan_nw_ids[2], self.vr9['name']))

        self.step.genStep("Verify appliance %s redistributes it's static routes and %s routes %s as LSA type 5 to %s outside the NSSA area." % (self.app_b['name'], self.vr5['name'], self.exp_ospf_rts_in_vr9, self.vr9['name']))
        assert_true(all([True if x in ospf_ext_type_2_rts else False for x in self.exp_ospf_rts_in_vr9]), 'Expected OSPF routes %s are missing on %s.' % (self.exp_ospf_rts_in_vr9, self.vr9['name']))

        self.step.genStep("Verify appliance %s learned routes %s from %s and %s." % (self.app_b['name'], self.exp_ospf_rts_in_app_b, self.vr5['name'], self.vr9['name']))
        app_b_ospf_rts = self.getSpOspfRoutes(self.app_b, segment=self.red_segment)
        prefixes = [x.split('/')[0] for x in app_b_ospf_rts]
        assert_true(all([True if x in prefixes else False for x in self.exp_ospf_rts_in_app_b]), 'One or more expected OSPF routes from %s are missing on %s.' % (self.exp_ospf_rts_in_app_b, self.app_b['name']))
        self.verifySpToSpOspfRedist(self.app_b, self.app_a, segment=self.red_segment)

        self.step.genStep('Verify that there are no ospf routes in %s segment.' % self.default_segment)
        app_b_ospf_rts_default_seg = self.getSpOspfRoutes(self.app_b, segment=self.default_segment)
        assert_equal(len(app_b_ospf_rts_default_seg), 0, 'Expected no.of ospf routes in %s segment are 0 but actual no.of routes are %s.' % (self.red_segment, len(app_b_ospf_rts_default_seg)))
        self.verifySpToSpOspfRedist(self.app_b, self.app_a, segment=self.default_segment)

    def tearDown(self):
        try:
            self.removeOspfOnVRs()
            removeVRBGPOSPF(self.vr5['vr_sess'], rm_type='bgp')
            removeVRBGPOSPF(self.vr6['vr_sess'], rm_type='bgp')
            removeVRRIP(self.vr9['vr_sess'])
            removeVRRIP(self.vr10['vr_sess'])
            self.disableOspf(self.app_b, segment=self.red_segment)
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)