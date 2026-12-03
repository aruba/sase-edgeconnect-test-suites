import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_dhrm_common,
    pytest.mark.bgp2_dhrm_transit,
    pytest.mark.TestDHRMTransitLocalPrefRebootBox
]
class TestDHRMTransitLocalPrefRebootBox(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29793: DHRM, BGP-Branch-Transit, Local preference, reboot box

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
        # Skip to check errors in messages log file when case involved with appliance reboot
        self.skip_errors = True

    def verifyBGPAdvertise(self):
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.step.genStep("Local Preference should be advertised to ibgp peers")
        subnet_adv = getVRSpecifyRoute(self.vrs[1]['vr_sess'], self.bgp_on_sp['0']['subnet'][0])
        localpref_1 = 'localpref %s' % self.bgp_pref[1]
        localpref_2 = 'localpref %s' % self.bgp_pref[2]
        assert_true(localpref_1 in subnet_adv and localpref_2 in subnet_adv)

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

        for sp, name in enumerate(self.sp_names):
            for nbr in self.bgp_on_sp[str(sp)]['neighbor']:
                self.step.genStep("Verify BGP Peer [%s] state should be expected: %s" % (nbr[0], self.nbr_states[-1]))
                ret = self.BGPCli.verifyBGPPeerState(self.spsessions[sp], nbr[0], self.nbr_states[-1])
                assert_true(ret)

        self.step.genStep("Sleep 100 seconds to update BGP route import/export")
        time.sleep(100)

        self.step.genStep("Configured local_pref value advertised to peer")
        subnet_adv = getVRSpecifyRoute(self.vrs[1]['vr_sess'], self.bgp_on_sp['0']['subnet'][0])
        localpref_1 = 'localpref %s' % self.bgp_pref[1]
        localpref_2 = 'localpref %s' % self.bgp_pref[2]
        assert_true(localpref_1 in subnet_adv and localpref_2 in subnet_adv)

    def test_DHRMTransitLocalPrefRebootBox(self):
        self.systemVxoaBGPPhaseTwoTemp()