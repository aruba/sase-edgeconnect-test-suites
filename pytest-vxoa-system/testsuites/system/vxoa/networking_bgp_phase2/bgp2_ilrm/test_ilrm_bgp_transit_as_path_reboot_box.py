import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.bgp2_ilrm_transit,
    pytest.mark.TestILRMTransitASPathRebootBox
]
class TestILRMTransitASPathRebootBox(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29940: ILRM 4 Port, BGP-Branch-Transit, reboot box

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecva']
        # VRs
        self.vr_names = ['sqabgp3-VR1', 'sqabgp3-VR2']
        # config VR1 as iBGP
        self.nbr_asn[1] = self.bgp_asn[0]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[0], self.router_id[0], self.bgp_redistribute],
                'neighbor': [
                    [self.vr1_g2, self.nbr_asn[1], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[1], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr2_g2, self.nbr_asn[2], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[2], self.sp_bgp_ka, self.sp_bgp_ht]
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
            },
            '1': {
                'asn': self.nbr_asn[2],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[2],
                'metric': self.vr_bgp_med[2],
                'neighbor': [
                    [self.ecva_wan1, self.bgp_asn[0], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[2]
            }
        }

    def verifyBGPAdvertise(self):
        self.step.genStep("For iBGP AS-Path should not be appended")
        ret1 = verifyASPrependCount(self.vrs[0]['vr_sess'], self.ecva_wan0, self.bgp_asn[0], self.as_path[1], 'iBGP')
        assert_true(ret1)
        self.step.genStep("For eBGP AS-Path should be appended")
        ret2 = verifyASPrependCount(self.vrs[1]['vr_sess'], self.ecva_wan1, self.bgp_asn[0], self.as_path[2], 'eBGP')
        assert_true(ret2)

    def modifyBGPConfig(self):
        self.step.genStep("Get BGP Config before reboot")
        self.bgp_cfg_old = sorted(self.BGPCli.getBGPConfig(self.spsessions[0]))
        self.step.genInfo("BGP Old Config: %s" % self.bgp_cfg_old)

        self.step.genStep("Reboot SP appliance")
        self.spsessions[0].execute('wr m')
        self.spsessions[0].execute('reboot')
        session.waitForAppliancesToReboot([self.spsessions[0]], final_wait=60)
        self.step.genStep("Regain appliance session")
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def verifyBGPBehavior(self):
        self.step.genStep("Get BGP Config after reboot")
        self.bgp_cfg_new = sorted(self.BGPCli.getBGPConfig(self.spsessions[0]))
        self.step.genInfo("BGP New Config: %s" % self.bgp_cfg_new)

        self.step.genStep("Soft reboot, configuration retained once appliance is up")
        assert_equal(self.bgp_cfg_old, self.bgp_cfg_new)

    def after(self):
        self.exchangeWaitTime()
        self.verifyBGPStatus()
        self.verifyBGPAdvertise()

    def test_ILRMTransitASPathRebootBox(self):
        self.systemVxoaBGPPhaseTwoTemp()