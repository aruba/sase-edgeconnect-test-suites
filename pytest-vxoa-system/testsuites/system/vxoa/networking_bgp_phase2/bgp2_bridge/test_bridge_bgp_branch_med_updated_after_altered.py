import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_bridge_common,
    pytest.mark.bgp2_bridge_branch,
    pytest.mark.bgp2_bridge_med,
    pytest.mark.TestBridgeBranchMEDUpdatedAfterAltered
]
class TestBridgeBranchMEDUpdatedAfterAltered(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-30082: Bridge 4 Port, BGP-Branch, alter MED values after exchange of routes

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvf']
        # VRs
        self.vr_names = ['sqabgp3-VR12', 'sqabgp3-VR13']
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[5], self.router_id[5], self.bgp_redistribute],
                'neighbor': [
                    [self.vr12_g2, self.nbr_asn[12], 'enable', self.bgp_med[0], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr13_g2, self.nbr_asn[13], 'enable', self.bgp_med[1], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[5]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': self.nbr_asn[12],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[12],
                'metric': self.vr_bgp_med[12],
                'neighbor': [
                    [self.ecvf_bvi0, self.bgp_asn[5], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[12]
            },
            '1': {
                'asn': self.nbr_asn[13],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[13],
                'metric': self.vr_bgp_med[13],
                'neighbor': [
                    [self.ecvf_bvi1, self.bgp_asn[5], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[13]
            }
        }
        # bgp metric, range: 0 ~ 999999999, normally we set metric in range: 1 ~ 9999
        self.bgp_med_new = random.sample(range(1, 9999 + 1), 3)

    def verifyBGPAdvertise(self):
        self.step.genStep("MED value should be sent to peer")
        ret1 = getMEDAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.ecvf_bvi0)
        assert_equal(ret1, self.bgp_med[0])
        ret2 = getMEDAdvertisedToNeighbor(self.vrs[1]['vr_sess'], self.ecvf_bvi1)
        assert_equal(ret2, self.bgp_med[1])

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
        ret1 = getMEDAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.ecvf_bvi0)
        assert_equal(ret1, self.bgp_med_new[0])
        ret2 = getMEDAdvertisedToNeighbor(self.vrs[1]['vr_sess'], self.ecvf_bvi1)
        assert_equal(ret2, self.bgp_med_new[1])

    def test_BridgeBranchMEDUpdatedAfterAltered(self):
        self.systemVxoaBGPPhaseTwoTemp()