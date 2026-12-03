import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_dhrm_common,
    pytest.mark.bgp2_dhrm_transit,
    pytest.mark.TestDHRMTransitLocalPrefChangeBGPParams
]
class TestDHRMTransitLocalPrefChangeBGPParams(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29792: DHRM, BGP-Branch-Transit, Local preference, change bgp configuration parameters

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
        self.mod_nbr = self.tb_params['VR11-G2']
        self.mod_asn = 403
        self.exp_state = ['Idle', 'Admin Down']

    def verifyBGPAdvertise(self):
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.step.genStep("Local Preference should be advertised to ibgp peers")
        subnet_adv = getVRSpecifyRoute(self.vrs[1]['vr_sess'], self.bgp_on_sp['0']['subnet'][0])
        localpref_1 = 'localpref %s' % self.bgp_pref[1]
        localpref_2 = 'localpref %s' % self.bgp_pref[2]
        assert_true(localpref_1 in subnet_adv and localpref_2 in subnet_adv)

    def modifyBGPConfig(self):
        self.step.genStep("Change iBGP parameters which can effect iBGP state")
        if self.is_821x:
            self.spsessions[0].execute('bgp neighbor %s remote-as %s' % (self.mod_nbr, self.mod_asn))
        else:
            remote_as_key = self.BGPCli.getBGPRelatedCLIKeywords(self.spsessions[0], 'branch')
            self.spsessions[0].execute('bgp neighbor %s remote-as %s %s' % (self.mod_nbr, self.mod_asn, remote_as_key))
        time.sleep(15)

    def verifyBGPBehavior(self):
        self.step.genStep("Check the behavior based on the changes made")
        self.verifyBGPStatus(0, self.mod_nbr, self.exp_state[0])

    def after(self):
        self.step.genStep("Change iBGP parameters which can effect iBGP state")
        if self.is_821x:
            self.spsessions[0].execute('bgp neighbor %s remote-as %s' % (self.mod_nbr, self.nbr_asn[11]))
        else:
            remote_as_key = self.BGPCli.getBGPRelatedCLIKeywords(self.spsessions[0], 'branch')
            self.spsessions[0].execute('bgp neighbor %s remote-as %s %s' % (self.mod_nbr, self.nbr_asn[11], remote_as_key))
        time.sleep(15)

    def test_DHRMTransitLocalPrefChangeBGPParams(self):
        self.systemVxoaBGPPhaseTwoTemp()
