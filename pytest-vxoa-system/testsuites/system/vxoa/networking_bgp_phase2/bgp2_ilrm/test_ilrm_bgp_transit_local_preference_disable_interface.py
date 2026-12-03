import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.bgp2_ilrm_transit,
    pytest.mark.TestILRMTransitLocalPrefDisableInterface
]
class TestILRMTransitLocalPrefDisableInterface(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29713: ILRM 4 Port, BGP-Branch-Transit, Local preference, disable interface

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
                     self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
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

    def verifyBGPAdvertise(self):
        self.step.genStep("Pulled out the interface")
        enableDisableVRInterface(self.vrs[0]['vr_sess'], 'disable', 2)
        #self.BGPCli.flapBGPPeerConnection(self.spsessions[0], self.vr1_g2, 10)

        self.exchangeWaitTime(60)

        self.step.genStep("BGP neighbour down")
        ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.vr1_g2, self.nbr_states[2])
        assert_true(ret)

        self.step.genStep("BGP neighbour routes withdrawn")
        nbr_route = self.BGPCli.getSubnet(self.spsessions[0], 'bgp', loops=2)
        assert_equal(len(nbr_route), 0)

        self.step.genStep("Once connectivity restored")
        enableDisableVRInterface(self.vrs[0]['vr_sess'], 'enable', 2)
        #self.BGPCli.flapBGPPeerConnection(self.spsessions[0], self.vr1_g2, 10)

        self.exchangeWaitTime(60)

        self.step.genStep("BGP neighbour Established")
        ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.vr1_g2, self.nbr_states[-1])
        assert_true(ret)

        self.step.genStep("Configured Local_pref exchanged")
        ret = verifySPAdvLocalPref(self.vrs[0]['vr_sess'], self.ecva_wan0, self.bgp_pref[0])
        assert_true(ret)

        self.step.genStep("BGP neighbour routes should be re-advertised")
        nbr_route = self.BGPCli.getSubnet(self.spsessions[0], 'bgp', loops=2)
        assert_true(len(nbr_route) > 0)

    def after(self):
        self.step.genStep('Enable VR1 G2')
        enableDisableVRInterface(self.vrs[0]['vr_sess'], 'enable', 2)

    def test_ILRMTransitLocalPrefDisableInterface(self):
        self.systemVxoaBGPPhaseTwoTemp()