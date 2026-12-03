import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_dhrm_common,
    pytest.mark.bgp2_dhrm_transit,
    pytest.mark.TestDHRMTransitASPathUpdatedAfterAltered
]
class TestDHRMTransitASPathUpdatedAfterAltered(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-30009: DHRM, BGP-Branch-Transit, alter As-path after bgp established

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecve']
        # VRs
        self.vr_names = ['sqabgp3-VR10', 'sqabgp3-VR11']
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[4], self.router_id[4], self.bgp_redistribute],
                'neighbor': [
                    [self.vr10_g2, self.nbr_asn[10], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     100, self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_g2, self.nbr_asn[11], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     100, self.as_path[1], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_v3, self.nbr_asn[11], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     100, self.as_path[2], self.sp_bgp_ka, self.sp_bgp_ht]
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
                    [self.ecve_lan0, self.bgp_asn[4], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0],
                    [self.ecve_vn30, self.bgp_asn[4], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[11]
            }
        }
        self.as_path_new = random.sample(list(range(0, 11)), 3)

    def verifyBGPAdvertise(self):
        self.step.genStep("Establish multiple eBGP peers with different AS count, AS-Path should be limited to peer")
        vr_sess_0 = self.vrs[0]['vr_sess']
        vr_sess_1 = self.vrs[1]['vr_sess']
        ret1 = verifyASPrependCount(vr_sess_0, self.ecve_wan0, self.bgp_asn[4], self.as_path[0], 'eBGP')
        assert_true(ret1)
        ret2 = verifyASPrependCount(vr_sess_1, self.ecve_lan0, self.bgp_asn[4], self.as_path[1], 'eBGP')
        assert_true(ret2)
        ret3 = verifyASPrependCount(vr_sess_1, self.ecve_vn30, self.bgp_asn[4], self.as_path[2], 'eBGP')
        assert_true(ret3)

    def modifyBGPConfig(self):
        self.step.genStep("Altered AS Prepend Count value after exchange of routes")
        if self.is_821x:
            rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[0])
            self.step.genInfo("rtmap_outbound(default): %s" % rtmap_outbound)
            for num, nbr in enumerate(self.bgp_on_sp['0']['neighbor']):
                nbr_out = "bgp_%s_out" % str(nbr[0]).replace('.', '')
                for key in rtmap_outbound[str(nbr_out)]['prio']:
                    rtmap_outbound[nbr_out]['prio'][str(key)]['set']['bgp_asn_prepend_cnt'] = self.as_path_new[num]
            self.step.genInfo("rtmap_outbound(updated): %s" % rtmap_outbound)
            ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[0])
            self.step.genInfo("ret_bgp_out: %s" % ret_bgp_out)
        else:
            for num, nbr in enumerate(self.bgp_on_sp['0']['neighbor']):
                self.spsessions[0].execute("bgp neighbor {} as-prepend {}".format(nbr[0], self.as_path_new[num]))
        self.step.genStep("Sleep 30 seconds for BGP session flap")
        time.sleep(30)

    def verifyBGPBehavior(self):
        self.step.genStep("Verify new AS Prepend Count value should be prepended")
        vr_sess_0 = self.vrs[0]['vr_sess']
        vr_sess_1 = self.vrs[1]['vr_sess']
        ret1 = verifyASPrependCount(vr_sess_0, self.ecve_wan0, self.bgp_asn[4], self.as_path_new[0], 'eBGP')
        assert_true(ret1)
        ret2 = verifyASPrependCount(vr_sess_1, self.ecve_lan0, self.bgp_asn[4], self.as_path_new[1], 'eBGP')
        assert_true(ret2)
        ret3 = verifyASPrependCount(vr_sess_1, self.ecve_vn30, self.bgp_asn[4], self.as_path_new[2], 'eBGP')
        assert_true(ret3)

    def test_DHRMTransitASPathUpdatedAfterAltered(self):
        self.systemVxoaBGPPhaseTwoTemp()