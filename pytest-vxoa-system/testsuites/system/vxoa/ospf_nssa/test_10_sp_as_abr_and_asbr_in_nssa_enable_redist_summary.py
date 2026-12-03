import lab_credentials
import pytest
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_nssa,
    pytest.mark.test_10_sp_as_abr_and_asbr_in_nssa_enable_redist_summary
]
class TestSpAsAbrAndAsbrInNssaEnableRedistSummary(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58851: Configure SP as ABR & ASBR in NSSA area, enable redistribution and summary. Verify it works fine.
    Test bed: SQA_Auto_VRF6, Segmentation not enabled
    Appliance B, VR5 : OSPF Area 1, NSSA
    VR5, VR6: BGP
    Appliance B, VR9: OSPF Area 0
    VR9, VR10: RIP
    Appliance B, VR7: BGP
    author: npadala
    """

    def init(self):
        self.vr_names = [self.tb_vrs[4], self.tb_vrs[5], self.tb_vrs[8], self.tb_vrs[9], self.tb_vrs[6]]   # using VR5, VR6, VR9, VR10, VR7
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr5 = self.vrs[0]
        self.vr6 = self.vrs[1]
        self.vr9 = self.vrs[2]
        self.vr10 = self.vrs[3]
        self.vr7 = self.vrs[4]
        self.vr9_lo_nws = ['.'.join([x.split('.')[0], '0', '0', '0']) for x in self.vr9_lo_ips]
        self.vr10_lo_nws = ['.'.join([x.split('.')[0], '0', '0', '0']) for x in self.vr10_lo_ips]
        self.vr5_g1_nw_id = '.'.join(self.vr_g1_ips[4].split('.')[:-1] + ['0'])
        self.vr6_g1_nw_id = '.'.join(self.vr_g1_ips[5].split('.')[:-1] + ['0'])
        self.vr9_g1_nw_id = '.'.join(self.vr_g1_ips[8].split('.')[:-1] + ['0'])
        self.vr10_g1_nw_id = '.'.join(self.vr_g1_ips[9].split('.')[:-1] + ['0'])
        self.vr9_vr10_lo_ips = self.vr9_lo_ips + self.vr10_lo_ips
        self.vr9_lo_nws.insert(0, self.ecvb_lan_ips[3])
        self.vr10_lo_nws.insert(0, self.ecvb_lan_ips[3])
        self.ospf_nssa_area = 1
        self.bgp_asn = 100
        self.nbr_asn = 100
        self.rtr_id = "%s.%s.%s.%s" % (random.randint(1, 126), random.randint(1, 254), random.randint(1, 254), random.randint(1, 254))
        self.app_b_static_rts = [x.split('/')[0] for x in self.app_b_default_seg_static_rts]
        self.exp_ospf_nssa_lsa7_rts_in_vr5 = self.app_b_static_rts + self.vr7_lo_ips
        self.exp_ospf_ia_rt_in_vr5 = [self.vr9_g1_nw_id]
        self.exp_ospf_lsa5_rts_in_vr9 = self.app_b_static_rts + self.vr5_lo_ips + self.vr6_lo_ips + self.vr7_lo_ips
        self.exp_ospf_ia_rt_in_vr9 = [self.vr5_g1_nw_id]
        self.exp_ospf_rts_in_app_b = self.vr5_lo_ips + self.vr6_lo_ips + self.vr9_lo_ips + [self.vr6_g1_nw_id] + self.vr10_lo_nws[1:]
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

    def test_10_SpAsAbrAndAsbrInNssaEnableRedistSummary(self):
        self.configBgpOnVR(self.vr5, self.vr_g1_ips[5], redist_internal=True)  # BGP VR5 & VR6
        self.configBgpOnVR(self.vr6, self.vr_g2_ips[4])   # BGP VR6 & VR5
        self.configBgpOnVR(self.vr7, self.ecvb_wan_ips[2])  # VR7 & Appliance B
        configVRRIP(self.vr9['vr_sess'], self.vr9_lo_nws, 2)  # RIP VR9 & VR10
        configVRRIP(self.vr10['vr_sess'], self.vr10_lo_nws, 2)  # RIP VR10 & VR9
        self.configOspfOnVR()

        self.deleteOspfInterface(self.app_b)
        self.deleteAreas(self.app_b)
        self.deleteBgpPeers(self.app_b)

        self.configBgp(self.app_b, asn=self.bgp_asn, rtr_id=self.rtr_id)
        self.addBgpPeer(self.app_b, peer_ip=self.vr_g1_ips[6], peer_asn=self.nbr_asn)  # VR7

        self.configOspf(self.app_b, rtr_id=self.rtr_id)
        self.addArea(self.app_b, area=('0.0.0.0'))
        self.addArea(self.app_b, area=(lab_credentials.get('ip_0001')), area_type=1, redist=True, summary=True, trans_role=1)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[5], area=(lab_credentials.get('ip_0001')))  # lan2
        self.addOspfInterface(self.app_b, self.ecvb_intfs[6], area=('0.0.0.0'))  # lan3

        assert_true(self.isBgpPeersStateEstablished(self.app_b, peers=[self.vr_g1_ips[6]]))
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.default_segment, neighbors=[self.vr_g1_ips[4], self.vr_g1_ips[8]]))  # VR5, VR9
        time.sleep(60)

        vr5_ospf_routes = self.getVrOspfRoutes(self.vr5['vr_sess'], full_details=True)
        prefixes = [x['prefix'] for x in vr5_ospf_routes]
        ospf_nssa_ext_type_2_rts = [x['prefix'] for x in vr5_ospf_routes if x['code'] == 'N2']
        ospf_inter_area_rts = [x['prefix'] for x in vr5_ospf_routes if x['code'] == 'IA']

        self.step.genStep('Verify inter area route %s is redistributed from the appliance %s to %s with in NSSA area.' % (self.exp_ospf_ia_rt_in_vr5, self.app_b['name'], self.vr5['name']))
        assert_equal(self.exp_ospf_ia_rt_in_vr5, ospf_inter_area_rts, 'OSPF Inter Area route %s is missing on %s' % (self.exp_ospf_ia_rt_in_vr5, self.vr5['name']))

        self.step.genStep("Verify appliance %s redistributes it's static routes and bgp learned routs %s from %s as LSA type 7 to %s with in NSSA area." % (self.app_b['name'], self.exp_ospf_nssa_lsa7_rts_in_vr5, self.vr7['name'], self.vr5['name']))
        assert_true(all([True if x in ospf_nssa_ext_type_2_rts else False for x in self.exp_ospf_nssa_lsa7_rts_in_vr5]), 'One or more expected NSSA OSPF routes from %s are missing on %s.' % (self.exp_ospf_nssa_lsa7_rts_in_vr5, self.vr5['name']))

        self.step.genStep("Verify appliance %s blocks routes %s from %s to %s in NSSA area." % (self.app_b['name'], self.vr9_vr10_lo_ips, self.vr9['name'], self.vr5['name']))
        assert_false(all([True if x in prefixes else False for x in self.vr9_vr10_lo_ips]), 'one or more rts from %s are redistributed to %s from the appliance %s.' % (self.vr9_vr10_lo_ips, self.vr5['name'], self.app_b['name']))

        vr9_ospf_routes = self.getVrOspfRoutes(self.vr9['vr_sess'], full_details=True)
        ospf_ext_type_2_rts = [x['prefix'] for x in vr9_ospf_routes if x['code'] == 'E2']
        ospf_inter_area_rts = [x['prefix'] for x in vr9_ospf_routes if x['code'] == 'IA']

        self.step.genStep('Verify inter area route %s is redistributed from the appliance %s to %s outside the NSSA area.' % (self.exp_ospf_ia_rt_in_vr9, self.app_b['name'], self.vr9['name']))
        assert_equal(self.exp_ospf_ia_rt_in_vr9, ospf_inter_area_rts, 'OSPF Inter Area route %s is missing on %s' % (self.exp_ospf_ia_rt_in_vr9, self.vr9['name']))

        self.step.genStep("Verify appliance %s redistributes it's static routes and %s routes %s as LSA type 5 to %s outside the NSSA area." % (self.app_b['name'], self.vr5['name'], self.exp_ospf_lsa5_rts_in_vr9, self.vr9['name']))
        assert_true(all([True if x in ospf_ext_type_2_rts else False for x in self.exp_ospf_lsa5_rts_in_vr9]), 'Expected OSPF routes %s are missing on %s.' % (self.exp_ospf_lsa5_rts_in_vr9, self.vr9['name']))

        self.step.genStep("Verify appliance %s learned routes %s from %s and %s." % (self.app_b['name'], self.exp_ospf_rts_in_app_b, self.vr5['name'], self.vr9['name']))
        app_b_ospf_rts = self.getSpOspfRoutes(self.app_b)
        prefixes = [x.split('/')[0] for x in app_b_ospf_rts]
        assert_true(all([True if x in prefixes else False for x in self.exp_ospf_rts_in_app_b]), 'One or more expected OSPF routes from %s are missing on %s.' % (self.exp_ospf_rts_in_app_b, self.app_b['name']))
        self.verifySpToSpOspfRedist(self.app_b, self.app_a)

    def tearDown(self):
        try:
            self.removeOspfOnVRs()
            removeVRBGPOSPF(self.vr5['vr_sess'], rm_type='bgp')
            removeVRBGPOSPF(self.vr6['vr_sess'], rm_type='bgp')
            removeVRBGPOSPF(self.vr7['vr_sess'], rm_type='bgp')
            removeVRRIP(self.vr9['vr_sess'])
            removeVRRIP(self.vr10['vr_sess'])
            self.disableOspf(self.app_b)
            self.disableBgp(self.app_b)
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)