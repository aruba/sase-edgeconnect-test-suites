import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.bgp2_ilrm_branch,
    pytest.mark.TestILRMBranchLocalPrefInfluenceInboundTraffic
]
class TestILRMBranchLocalPrefInfluenceInboundTraffic(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29679: ILRM 4 Port, BGP-Branch, Local preference should influence inbound traffic

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvc', 'sqabgp3-ecvd']
        # VRs
        self.vr_names = ['sqabgp3-VR7']
        # config VR7 as iBGP
        self.bgp_asn[3] = self.bgp_asn[2]
        self.nbr_asn[7] = self.bgp_asn[2]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[2], self.router_id[2], self.bgp_redistribute],
                'neighbor': [
                    [self.vr7_g2, self.nbr_asn[7], 'enable', 0, self.bgp_br, self.bgp_map[0], self.bgp_pwd, 'enable',
                     self.bgp_pref[1], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[2]
            },
            '1': {
                'config': [self.bgp_enable, self.bgp_asn[3], self.router_id[3], self.bgp_redistribute],
                'neighbor': [
                    [self.vr7_g2, self.nbr_asn[7], 'enable', 0, self.bgp_br, self.bgp_map[0], self.bgp_pwd, 'enable',
                     self.bgp_pref[2], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[2]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': self.nbr_asn[7],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[7],
                'metric': self.vr_bgp_med[7],
                'neighbor': [
                    [self.ecvc_wan0, self.bgp_asn[2], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0],
                    [self.ecvd_wan0, self.bgp_asn[3], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[7]
            }
        }

    def verifyBGPAdvertise(self):
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)
        self.step.genStep("Local Preference should be advertised to ibgp peers")
        local_pref_adv = getVRSpecifyRoute(self.vrs[0]['vr_sess'], self.bgp_on_sp['0']['subnet'][0])
        localpref_1 = 'localpref %s' % self.bgp_pref[1]
        localpref_2 = 'localpref %s' % self.bgp_pref[2]
        assert_true(localpref_1 in local_pref_adv and localpref_2 in local_pref_adv)

    def verifyBGPBehavior(self):
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)
        self.step.genStep("And higher local_pref preferred")
        local_pref_best = getVRSpecifyRoute(self.vrs[0]['vr_sess'], self.bgp_on_sp['0']['subnet'][0], bestpath=1)
        localpref_3 = 'localpref %s' % max(self.bgp_pref[1], self.bgp_pref[2])
        assert_true(localpref_3 in local_pref_best)

    def test_ILRMBranchLocalPrefInfluenceInboundTraffic(self):
        self.systemVxoaBGPPhaseTwoTemp()