import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_dhrm_common,
    pytest.mark.bgp2_dhrm_branch,
    pytest.mark.TestDHRMBranchMEDUpdatedAfterAltered
]
class TestDHRMBranchMEDUpdatedAfterAltered(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-30095: DHRM, BGP-Branch, alter MED values after exchange of routes

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecve']
        # VRs
        self.vr_names = ['sqabgp3-VR10', 'sqabgp3-VR11']
        # config VR10 as iBGP
        self.nbr_asn[10] = self.bgp_asn[4]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[4], self.router_id[4], self.bgp_redistribute],
                'neighbor': [
                    [self.vr10_g2, self.nbr_asn[10], 'enable', self.bgp_med[0], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_g2, self.nbr_asn[11], 'enable', self.bgp_med[1], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_v3, self.nbr_asn[11], 'enable', self.bgp_med[2], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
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
        # bgp metric, range: 0 ~ 999999999, normally we set metric in range: 1 ~ 9999
        self.bgp_med_new = random.sample(range(1, 9999+1), 3)

    def verifyBGPAdvertise(self):
        self.step.genStep("MED value should be sent to peer")
        ret1 = getMEDAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.ecve_wan0)
        assert_equal(ret1, self.bgp_med[0])
        ret2 = getMEDAdvertisedToNeighbor(self.vrs[1]['vr_sess'], self.ecve_lan0)
        assert_equal(ret2, self.bgp_med[1])
        ret3 = getMEDAdvertisedToNeighbor(self.vrs[1]['vr_sess'], self.ecve_vn30)
        assert_equal(ret3, self.bgp_med[2])

    def modifyBGPConfig(self):
        self.step.genStep("Altered MED value after exchange of routes")
        if self.is_821x:
            rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[0])
            self.step.genInfo("rtmap_outbound(default): %s" % rtmap_outbound)
            for num, nbr in enumerate(self.bgp_on_sp['0']['neighbor']):
                rt_map_out = 'bgp_%s_out' % str(nbr[0]).replace('.', '')
                for key in rtmap_outbound[str(rt_map_out)]["prio"]:
                    rtmap_outbound[str(rt_map_out)]["prio"][str(key)]['set']['bgp_med'] = self.bgp_med_new[num]
            self.step.genInfo("rtmap_outbound(modified): %s" % rtmap_outbound)
            ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[0])
            self.step.genInfo("ret_bgp_out: %s" % ret_bgp_out)
        else:
            med_key = self.BGPCli.getBGPRelatedCLIKeywords(self.spsessions[0], 'med')
            for num, nbr in enumerate(self.bgp_on_sp['0']['neighbor']):
                self.spsessions[0].execute("bgp neighbor {} {} {}".format(nbr[0], med_key, self.bgp_med_new[num]))
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

    def verifyBGPBehavior(self):
        self.step.genStep("new MED value should be sent to peer")
        ret1 = getMEDAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.ecve_wan0)
        assert_equal(ret1, self.bgp_med_new[0])
        ret2 = getMEDAdvertisedToNeighbor(self.vrs[1]['vr_sess'], self.ecve_lan0)
        assert_equal(ret2, self.bgp_med_new[1])
        ret3 = getMEDAdvertisedToNeighbor(self.vrs[1]['vr_sess'], self.ecve_vn30)
        assert_equal(ret3, self.bgp_med_new[2])

    def test_DHRMBranchMEDUpdatedAfterAltered(self):
        self.systemVxoaBGPPhaseTwoTemp()