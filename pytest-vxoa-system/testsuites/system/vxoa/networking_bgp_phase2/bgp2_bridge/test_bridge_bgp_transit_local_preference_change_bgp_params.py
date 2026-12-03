import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_bridge_common,
    pytest.mark.bgp2_bridge_transit,
    pytest.mark.TestBridgeTransitLocalPrefChangeBGPParams
]
class TestBridgeTransitLocalPrefChangeBGPParams(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29753: Bridge 4 Port, BGP-Branch-Transit, Local preference, change bgp configuration parameters

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvf']
        # VRs
        self.vr_names = ['sqabgp3-VR12', 'sqabgp3-VR13']
        # config VR13 as iBGP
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
        self.mod_nbr = self.tb_params['VR13-G2']
        self.mod_asn = 503
        self.exp_state = ['Idle', 'Admin Down']

    def verifyBGPAdvertise(self):
        self.step.genStep("Local Preference should be advertised to iBGP peer")
        subnet_adv_13 = getVRSpecifyRoute(self.vrs[1]['vr_sess'], self.bgp_on_sp['0']['subnet'][0])
        localpref_13 = 'localpref %s' % self.bgp_pref[2]
        assert_true(localpref_13 in subnet_adv_13)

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
            self.spsessions[0].execute('bgp neighbor %s remote-as %s' % (self.mod_nbr, self.nbr_asn[13]))
        else:
            remote_as_key = self.BGPCli.getBGPRelatedCLIKeywords(self.spsessions[0], 'branch')
            self.spsessions[0].execute('bgp neighbor %s remote-as %s %s' % (self.mod_nbr, self.nbr_asn[13], remote_as_key))
        time.sleep(15)

    def test_BridgeTransitLocalPrefChangeBGPParams(self):
        self.systemVxoaBGPPhaseTwoTemp()
