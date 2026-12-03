import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.bgp2_ilrm_transit,
    pytest.mark.TestILRMTransitLocalPrefChangeBGPParams
]
class TestILRMTransitLocalPrefChangeBGPParams(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29714: ILRM 4 Port, BGP-Branch-Transit, Local preference, change bgp configuration parameters

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecva']
        # VRs
        self.vr_names = ['sqabgp3-VR1']
        # config VR1 as iBGP
        self.nbr_asn[1] = self.bgp_asn[0]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[0], self.router_id[0], self.bgp_redistribute],
                'neighbor': [
                    [self.vr1_g2, self.nbr_asn[1], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[1], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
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
            }
        }
        self.mod_nbr = self.tb_params['VR1-G2']
        self.mod_asn = self.bgp_asn[1]
        self.exp_state = ['Idle', 'Admin Down']

    def verifyBGPAdvertise(self):
        self.step.genStep("Local Preference should be advertised to ibgp peers")
        subnet_adv = getVRSpecifyRoute(self.vrs[0]['vr_sess'], self.bgp_on_sp['0']['subnet'][0])
        localpref_1 = 'localpref %s' % self.bgp_pref[1]
        assert_true(localpref_1 in subnet_adv)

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
            self.spsessions[0].execute('bgp neighbor %s remote-as %s' % (self.mod_nbr, self.nbr_asn[1]))
        else:
            remote_as_key = self.BGPCli.getBGPRelatedCLIKeywords(self.spsessions[0], 'branch')
            self.spsessions[0].execute('bgp neighbor %s remote-as %s %s' % (self.mod_nbr, self.nbr_asn[1], remote_as_key))
        time.sleep(15)

    def test_ILRMTransitLocalPrefChangeBGPParams(self):
        self.systemVxoaBGPPhaseTwoTemp()