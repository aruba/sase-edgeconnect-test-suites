import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_bridge_common,
    pytest.mark.bgp2_bridge_transit,
    pytest.mark.TestBridgeTransitLocalPrefDisableInterface
]
class TestBridgeTransitLocalPrefDisableInterface(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29752: Bridge 4 Port, BGP-Branch-Transit, Local preference, disable interface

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

    def verifyBGPAdvertise(self):
        self.step.genStep("Pulled out the interface VR13 G2")
        enableDisableVRInterface(self.vrs[1]['vr_sess'], 'disable', 2)

        self.spsessions[0].execute("bgp neighbor %s disable" % self.vr13_g2)
        time.sleep(10)
        self.spsessions[0].execute("bgp neighbor %s enable" % self.vr13_g2)
        self.step.genStep("Sleep 30 seconds for BGP session flap")
        time.sleep(30)

        self.step.genStep("BGP neighbour down")
        ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.vr13_g2, self.nbr_states[2])
        assert_true(ret)

        self.step.genStep("BGP neighbour routes withdrawn")
        nbr_route = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr13_g2)
        assert_equal(len(nbr_route), 0)

        self.step.genStep("Enable VR13 G2, Once connectivity restored")
        enableDisableVRInterface(self.vrs[1]['vr_sess'], 'enable', 2)
        self.spsessions[0].execute("bgp neighbor %s disable" % self.vr13_g2)
        time.sleep(10)
        self.spsessions[0].execute("bgp neighbor %s enable" % self.vr13_g2)
        self.step.genStep("Sleep 30 seconds for BGP session flap")
        time.sleep(30)

        self.step.genStep("BGP neighbour Established")
        ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.vr13_g2, self.nbr_states[-1])
        assert_true(ret)

        self.step.genStep("Configured Local_pref exchanged")
        ret = verifySPAdvLocalPref(self.vrs[1]['vr_sess'], self.ecvf_bvi1, self.bgp_pref[2])
        assert_true(ret)

    def after(self):
        self.step.genStep('Enable VR13 G2')
        enableDisableVRInterface(self.vrs[1]['vr_sess'], 'enable', 2)

    def test_BridgeTransitLocalPrefDisableInterface(self):
        self.systemVxoaBGPPhaseTwoTemp()