import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_dhrm_common,
    pytest.mark.bgp2_dhrm_transit,
    pytest.mark.TestDHRMTransitLocalPrefUpdatedAfterAltered
]
class TestDHRMTransitLocalPrefUpdatedAfterAltered(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29789: DHRM, BGP-Branch-Transit, Local preference, alter local pref after exchange of routes

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecve']
        # VRs
        self.vr_names = ['sqabgp3-VR10', 'sqabgp3-VR11']
        # config VR11 as iBGP
        self.nbr_asn[11] = self.bgp_asn[4]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[4], self.router_id[4], self.bgp_redistribute],
                'neighbor': [
                    [self.vr10_g2, self.nbr_asn[10], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_g2, self.nbr_asn[11], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[1], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_v3, self.nbr_asn[11], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[2], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[4]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': self.nbr_asn[10],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[10],
                'metric': self.vr_bgp_med[10],
                'neighbor': [
                    [self.ecve_wan0, self.bgp_asn[4], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[10]
            },
            '1': {
                'asn': self.nbr_asn[11],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[11],
                'metric': self.vr_bgp_med[11],
                'neighbor': [
                    [self.ecve_lan0, self.bgp_asn[4], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht,
                     self.vr_bgp_weight[0]],
                    [self.ecve_vn30, self.bgp_asn[4], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht,
                     self.vr_bgp_weight[1]]
                ],
                'subnet': self.user_subnet_on_vr[11]
            }
        }
        self.bgp_pref_new = random.sample(range(0, 4294967295 + 1), 2)

    def verifyBGPAdvertise(self):
        self.step.genStep("Local Preference should be advertised to ibgp peers")
        local_pref_adv = getVRSpecifyRoute(self.vrs[1]['vr_sess'], self.bgp_on_sp['0']['subnet'][0])
        localpref_1 = 'localpref %s' % self.bgp_pref[1]
        localpref_2 = 'localpref %s' % self.bgp_pref[2]
        assert_true(localpref_1 in local_pref_adv and localpref_2 in local_pref_adv)

    def modifyBGPConfig(self):
        self.step.genStep("Altered local_pref value after exchange of routes")
        if self.is_821x:
            rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[0])
            self.step.genInfo("rtmap_outbound(default): %s" % rtmap_outbound)

            nbr_out = "bgp_%s_out" % str(self.vr11_g2).replace('.', '')
            for key in rtmap_outbound[str(nbr_out)]['prio']:
                rtmap_outbound[nbr_out]['prio'][str(key)]['set']['bgp_lcl_pref'] = self.bgp_pref_new[0]

            nbr_out = "bgp_%s_out" % str(self.vr11_v3).replace('.', '')
            for key in rtmap_outbound[str(nbr_out)]['prio']:
                rtmap_outbound[nbr_out]['prio'][str(key)]['set']['bgp_lcl_pref'] = self.bgp_pref_new[1]

            self.step.genInfo("rtmap_outbound(updated): %s" % rtmap_outbound)
            ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[0])
            self.step.genInfo("ret_bgp_out: %s" % ret_bgp_out)
        else:
            self.spsessions[0].execute("bgp neighbor {} local-preference {}".format(self.vr11_g2, self.bgp_pref_new[0]))
            self.spsessions[0].execute("bgp neighbor {} local-preference {}".format(self.vr11_v3, self.bgp_pref_new[1]))
        self.BGPCli.flapBGPPeerConnection(self.spsessions[0], self.vr11_g2)
        self.BGPCli.flapBGPPeerConnection(self.spsessions[0], self.vr11_v3)
        self.exchangeWaitTime()
        self.verifyBGPStatus()

    def verifyBGPBehavior(self):
        self.step.genStep("Verify new local_pref sent working as expected")
        local_pref_adv = getVRSpecifyRoute(self.vrs[1]['vr_sess'], self.bgp_on_sp['0']['subnet'][0])
        localpref_3 = 'localpref %s' % self.bgp_pref_new[0]
        localpref_4 = 'localpref %s' % self.bgp_pref_new[1]
        assert_true(localpref_3 in local_pref_adv and localpref_4 in local_pref_adv)

    def test_DHRMTransitLocalPrefUpdatedAfterAltered(self):
        self.systemVxoaBGPPhaseTwoTemp()