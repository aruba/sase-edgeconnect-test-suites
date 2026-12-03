import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_bridge_common,
    pytest.mark.bgp2_bridge_transit,
    pytest.mark.TestBridgeTransitLocalPrefUpdatedAfterAltered
]
class TestBridgeTransitLocalPrefUpdatedAfterAltered(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29750: Bridge 4 Port, BGP-Branch-Transit, Local preference, alter local pref after exchange of routes

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvf']
        # VRs
        self.vr_names = ['sqabgp3-VR12', 'sqabgp3-VR13']
        # config VRs as iBGP
        self.nbr_asn[12] = self.bgp_asn[5]
        self.nbr_asn[13] = self.bgp_asn[5]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[5], self.router_id[5], self.bgp_redistribute],
                'neighbor': [
                    [self.vr12_g2, self.nbr_asn[12], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[1], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr13_g2, self.nbr_asn[13], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[2], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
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
        self.bgp_pref_new = random.sample(range(0, 4294967295 + 1), 2)

    def verifyBGPAdvertise(self):
        self.step.genStep("Local Preference should be advertised to ibgp peers")
        ret_1 = verifySPAdvLocalPref(self.vrs[0]['vr_sess'], self.ecvf_bvi0, self.bgp_pref[1])
        assert_true(ret_1)
        ret_2 = verifySPAdvLocalPref(self.vrs[1]['vr_sess'], self.ecvf_bvi1, self.bgp_pref[2])
        assert_true(ret_2)

    def modifyBGPConfig(self):
        self.step.genStep("Altered local_pref value after exchange of routes")
        if self.is_821x:
            rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[0])
            self.step.genInfo("rtmap_outbound(default): %s" % rtmap_outbound)

            nbr_out = "bgp_%s_out" % str(self.vr12_g2).replace('.', '')
            for key in rtmap_outbound[str(nbr_out)]['prio']:
                rtmap_outbound[nbr_out]['prio'][str(key)]['set']['bgp_lcl_pref'] = self.bgp_pref_new[0]

            nbr_out = "bgp_%s_out" % str(self.vr13_g2).replace('.', '')
            for key in rtmap_outbound[str(nbr_out)]['prio']:
                rtmap_outbound[nbr_out]['prio'][str(key)]['set']['bgp_lcl_pref'] = self.bgp_pref_new[1]

            self.step.genInfo("rtmap_outbound(updated): %s" % rtmap_outbound)
            ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[0])
            self.step.genInfo("ret_bgp_out: %s" % ret_bgp_out)
        else:
            self.spsessions[0].execute("bgp neighbor {} local-preference {}".format(self.vr12_g2, self.bgp_pref_new[0]))
            self.spsessions[0].execute("bgp neighbor {} local-preference {}".format(self.vr13_g2, self.bgp_pref_new[1]))
        self.step.genStep("Sleep 30 seconds for BGP session flap")
        time.sleep(30)

    def verifyBGPBehavior(self):
        self.step.genStep("Verify new local_pref sent working as expected")
        ret_3 = verifySPAdvLocalPref(self.vrs[0]['vr_sess'], self.ecvf_bvi0, self.bgp_pref_new[0])
        assert_true(ret_3)
        ret_4 = verifySPAdvLocalPref(self.vrs[1]['vr_sess'], self.ecvf_bvi1, self.bgp_pref_new[1])
        assert_true(ret_4)

    def test_BridgeTransitLocalPrefUpdatedAfterAltered(self):
        self.systemVxoaBGPPhaseTwoTemp()
