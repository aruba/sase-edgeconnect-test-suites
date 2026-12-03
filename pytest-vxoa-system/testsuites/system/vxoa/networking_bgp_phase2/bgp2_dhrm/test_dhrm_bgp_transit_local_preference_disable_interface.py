import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_dhrm_common,
    pytest.mark.bgp2_dhrm_transit,
    pytest.mark.TestDHRMTransitLocalPrefDisableInterface
]
class TestDHRMTransitLocalPrefDisableInterface(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29791: DHRM, BGP-Branch-Transit, Local preference, disable interface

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

    def verifyBGPAdvertise(self):
        self.step.genStep("Pulled out the interface")
        enableDisableVRInterface(self.vrs[0]['vr_sess'], 'disable', 2)

        self.spsessions[0].execute("bgp neighbor %s disable" % self.vr10_g2)
        time.sleep(10)
        self.spsessions[0].execute("bgp neighbor %s enable" % self.vr10_g2)
        self.step.genStep("Sleep 30 seconds for BGP session flap")
        time.sleep(30)

        self.step.genStep("BGP neighbour down")
        ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.vr10_g2, self.nbr_states[2])
        assert_true(ret)

        self.step.genStep("BGP neighbour routes withdrawn, or state to be DOWN")
        # nbr_route = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr10_g2)
        # assert_equal(len(nbr_route), 0)
        exp_ss_cnt = 0
        cmd_local = "sc sh subnet dump ipv4 | grep %s | grep 'DOWN' | wc -l" % self.vr10_g2
        applianceCliToShell(self.spsessions[0])
        for num in range(1, 11):
            exp_ss_cnt = self.spsessions[0].execute(cmd_local)
            if int(exp_ss_cnt) >= 1:
                break
            else:
                time.sleep(15)
        applianceShellToCli(self.spsessions[0])
        assert_true(int(exp_ss_cnt) >= 1)

        self.step.genStep("Once connectivity restored")
        enableDisableVRInterface(self.vrs[0]['vr_sess'], 'enable', 2)
        self.spsessions[0].execute("bgp neighbor %s disable" % self.vr10_g2)
        time.sleep(10)
        self.spsessions[0].execute("bgp neighbor %s enable" % self.vr10_g2)
        self.step.genStep("Sleep 30 seconds for BGP session flap")
        time.sleep(30)

        self.step.genStep("BGP neighbour Established")
        ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.vr10_g2, self.nbr_states[-1])
        assert_true(ret)

        self.step.genStep("Configured Local_pref exchanged")
        ret = verifySPAdvLocalPref(self.vrs[0]['vr_sess'], self.ecve_wan0, self.bgp_pref[0])
        assert_true(ret)

    def after(self):
        self.step.genStep('Enable VR11 G2')
        enableDisableVRInterface(self.vrs[0]['vr_sess'], 'enable', 2)

    def test_DHRMTransitLocalPrefDisableInterface(self):
        self.systemVxoaBGPPhaseTwoTemp()