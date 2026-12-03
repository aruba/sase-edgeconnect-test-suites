import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.bgp2_ilrm_transit,
    pytest.mark.TestILRMTransitASPathUpdatedAfterAltered
]
class TestILRMTransitASPathUpdatedAfterAltered(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29937: ILRM 4 Port, BGP-Branch-Transit, alter As-path after bgp established

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecva']
        # VRs
        self.vr_names = ['sqabgp3-VR1', 'sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4']
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[0], self.router_id[0], self.bgp_redistribute],
                'neighbor': [
                    [self.vr1_g2, self.nbr_asn[1], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     100, self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr2_g2, self.nbr_asn[2], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     100, self.as_path[1], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr3_g1, self.nbr_asn[3], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     100, self.as_path[2], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr4_g1, self.nbr_asn[4], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     100, self.as_path[3], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[0]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': self.nbr_asn[1],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[1],
                'metric': self.vr_bgp_med[1],
                'neighbor': [
                    [self.ecva_wan0, self.bgp_asn[0], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[1]
            },
            '1': {
                'asn': self.nbr_asn[2],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[2],
                'metric': self.vr_bgp_med[2],
                'neighbor': [
                    [self.ecva_wan1, self.bgp_asn[0], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[2]
            },
            '2': {
                'asn': self.nbr_asn[3],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[3],
                'metric': self.vr_bgp_med[3],
                'neighbor': [
                    [self.ecva_lan0, self.bgp_asn[0], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[3]
            },
            '3': {
                'asn': self.nbr_asn[4],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[4],
                'metric': self.vr_bgp_med[4],
                'neighbor': [
                    [self.ecva_lan1, self.bgp_asn[0], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[4]
            }
        }

    def verifyBGPAdvertise(self):
        self.step.genStep("Establish multiple eBGP peers with different AS count, AS-Path should be limited to peer")
        ret1 = verifyASPrependCount(self.vrs[0]['vr_sess'], self.ecva_wan0, self.bgp_asn[0], self.as_path[0], 'eBGP')
        assert_true(ret1)
        ret2 = verifyASPrependCount(self.vrs[1]['vr_sess'], self.ecva_wan1, self.bgp_asn[0], self.as_path[1], 'eBGP')
        assert_true(ret2)
        ret3 = verifyASPrependCount(self.vrs[2]['vr_sess'], self.ecva_lan0, self.bgp_asn[0], self.as_path[2], 'eBGP')
        assert_true(ret3)
        ret4 = verifyASPrependCount(self.vrs[3]['vr_sess'], self.ecva_lan1, self.bgp_asn[0], self.as_path[3], 'eBGP')
        assert_true(ret4)

    def modifyBGPConfig(self):
        self.step.genStep("Altered AS Prepend Count value after exchange of routes")
        if self.is_821x:
            rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[0])
            self.step.genInfo("rtmap_outbound(default): %s" % rtmap_outbound)
            for num, nbr in enumerate(self.bgp_on_sp['0']['neighbor']):
                nbr_out = "bgp_%s_out" % str(nbr[0]).replace('.', '')
                for key in rtmap_outbound[str(nbr_out)]['prio']:
                    rtmap_outbound[nbr_out]['prio'][str(key)]['set']['bgp_asn_prepend_cnt'] = self.as_path[num + 1]
            self.step.genInfo("rtmap_outbound(updated): %s" % rtmap_outbound)
            ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[0])
            self.step.genInfo("ret_bgp_out: %s" % ret_bgp_out)
        else:
            for num, nbr in enumerate(self.bgp_on_sp['0']['neighbor']):
                self.spsessions[0].execute("bgp neighbor {} as-prepend {}".format(nbr[0], self.as_path[num+1]))
        self.step.genStep("Sleep 30 seconds for BGP session flap")
        time.sleep(30)

    def verifyBGPBehavior(self):
        self.step.genStep("Verify new AS Prepend Count value should be prepended")
        ret1 = verifyASPrependCount(self.vrs[0]['vr_sess'], self.ecva_wan0, self.bgp_asn[0], self.as_path[1], 'eBGP')
        assert_true(ret1)
        ret2 = verifyASPrependCount(self.vrs[1]['vr_sess'], self.ecva_wan1, self.bgp_asn[0], self.as_path[2], 'eBGP')
        assert_true(ret2)
        ret3 = verifyASPrependCount(self.vrs[2]['vr_sess'], self.ecva_lan0, self.bgp_asn[0], self.as_path[3], 'eBGP')
        assert_true(ret3)
        ret4 = verifyASPrependCount(self.vrs[3]['vr_sess'], self.ecva_lan1, self.bgp_asn[0], self.as_path[4], 'eBGP')
        assert_true(ret4)

    def test_ILRMTransitASPathUpdatedAfterAltered(self):
        self.systemVxoaBGPPhaseTwoTemp()