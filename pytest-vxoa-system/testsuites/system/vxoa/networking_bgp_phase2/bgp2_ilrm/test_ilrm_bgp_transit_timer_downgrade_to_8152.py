import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import appliancehelper


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.bgp2_ilrm_transit,
    pytest.mark.TestILRMTransitTimerDowngrade8152
]
class TestILRMTransitTimerDowngrade8152(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29844: ILRM 4 Port, BGP-Branch-Transit, downgrade to <redacted-ip>

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecva']
        # VRs
        self.vr_names = ['sqabgp3-VR1', 'sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4']
        # config VR10 as iBGP
        self.nbr_asn[4] = self.bgp_asn[0]
        # Timer valid range should be 0 ~ 65535 and keep alive time will be 1/3 of hold time
        # The default Hold time is 90 seconds, and Keep-alive time is 30 seconds
        self.sp_ht = [60, 75, 90, 108]
        self.sp_ka = [20, 25, 30, 36]
        # The default Hold time is 180 seconds, and Keep-alive time is 60 seconds
        self.vr_ht = [66, 72, 99, 120]
        self.vr_ka = [22, 24, 33, 40]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[0], self.router_id[0], self.bgp_redistribute],
                'neighbor': [
                    [self.vr1_g2, self.nbr_asn[1], 'enable', self.bgp_med[0], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_ka[0], self.sp_ht[0]],
                    [self.vr2_g2, self.nbr_asn[2], 'enable', self.bgp_med[1], self.bgp_tr, self.bgp_map[1],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_ka[1], self.sp_ht[1]],
                    [self.vr3_g1, self.nbr_asn[3], 'enable', self.bgp_med[2], self.bgp_pe, self.bgp_map[2],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_ka[2], self.sp_ht[2]],
                    [self.vr4_g1, self.nbr_asn[4], 'enable', self.bgp_med[2], self.bgp_tr, self.bgp_map[1],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_ka[3], self.sp_ht[3]]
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
                    [self.ecva_wan0, self.bgp_asn[0], self.bgp_pwd, self.vr_ka[0], self.vr_ht[0], 0]
                ],
                'subnet': self.user_subnet_on_vr[1]
            },
            '1': {
                'asn': self.nbr_asn[2],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[2],
                'metric': self.vr_bgp_med[2],
                'neighbor': [
                    [self.ecva_wan1, self.bgp_asn[0], self.bgp_pwd, self.vr_ka[1], self.vr_ht[1], 0]
                ],
                'subnet': self.user_subnet_on_vr[2]
            },
            '2': {
                'asn': self.nbr_asn[3],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[3],
                'metric': self.vr_bgp_med[3],
                'neighbor': [
                    [self.ecva_lan0, self.bgp_asn[0], self.bgp_pwd, self.vr_ka[2], self.vr_ht[2], 0]
                ],
                'subnet': self.user_subnet_on_vr[3]
            },
            '3': {
                'asn': self.nbr_asn[4],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[4],
                'metric': self.vr_bgp_med[4],
                'neighbor': [
                    [self.ecva_lan1, self.bgp_asn[0], self.bgp_pwd, self.vr_ka[3], self.vr_ht[3], 0]
                ],
                'subnet': self.user_subnet_on_vr[4]
            }
        }
        self.get_vxoa_8152 = 1
        # Skip to check errors in messages log file when case involved with appliance reboot
        self.skip_errors = True

    def before(self):
        # Appliance init vxoa version
        self.vxoa_init = getApplianceVersion(self.spsessions[0], 'full')
        self.step.genInfo("Appliance current version: %s" % self.vxoa_init)
        # Downgrade to specific version <redacted-ip>_65953, because mi3 does NOT have the branch <redacted-ip> newest version
        # self.vxoa_8152 = appliancehelper.getLatestImageVersion('<redacted-ip>')
        # self.step.genInfo("Branch <redacted-ip> newest versions: %s" % self.vxoa_8152)
        # self.image_8152 = "http://mi3/builds/latest/image-%s.img" % self.vxoa_8152
        self.step.genInfo("Downgrade to branch 8152 version: %s, image: %s" % (self.vxoa_8152, self.image_8152))

    def verifyBGPAdvertise(self):
        self.step.genStep("Configure different BGP timers on SP and VRs")

        self.step.genStep("Check the timers accepted on SP")
        ret1 = self.BGPCli.getBGPPeerTimers(self.spsessions[0], self.vr1_g2)
        assert_equal(ret1['cfg']['ka'], self.sp_ka[0])
        assert_equal(ret1['cfg']['ht'], self.sp_ht[0])

        ret2 = self.BGPCli.getBGPPeerTimers(self.spsessions[0], self.vr2_g2)
        assert_equal(ret2['cfg']['ka'], self.sp_ka[1])
        assert_equal(ret2['cfg']['ht'], self.sp_ht[1])

        ret3 = self.BGPCli.getBGPPeerTimers(self.spsessions[0], self.vr3_g1)
        assert_equal(ret3['cfg']['ka'], self.sp_ka[2])
        assert_equal(ret3['cfg']['ht'], self.sp_ht[2])

        ret4 = self.BGPCli.getBGPPeerTimers(self.spsessions[0], self.vr4_g1)
        assert_equal(ret4['cfg']['ka'], self.sp_ka[3])
        assert_equal(ret4['cfg']['ht'], self.sp_ht[3])

        self.step.genStep("Check the timers accepted on VRs")
        ret5 = getVRTimers(self.vrs[0]['vr_sess'], self.ecva_wan0)
        assert_equal(ret5['cfg']['ka'], self.vr_ka[0])
        assert_equal(ret5['cfg']['ht'], self.vr_ht[0])

        ret6 = getVRTimers(self.vrs[1]['vr_sess'], self.ecva_wan1)
        assert_equal(ret6['cfg']['ka'], self.vr_ka[1])
        assert_equal(ret6['cfg']['ht'], self.vr_ht[1])

        ret7 = getVRTimers(self.vrs[2]['vr_sess'], self.ecva_lan0)
        assert_equal(ret7['cfg']['ka'], self.vr_ka[2])
        assert_equal(ret7['cfg']['ht'], self.vr_ht[2])

        ret8 = getVRTimers(self.vrs[3]['vr_sess'], self.ecva_lan1)
        assert_equal(ret8['cfg']['ka'], self.vr_ka[3])
        assert_equal(ret8['cfg']['ht'], self.vr_ht[3])

        self.step.genStep("Lower hold timer of both should be accepted by both")
        assert_true(ret1['act']['ht'] == ret5['act']['ht'] == min(self.sp_ht[0], self.vr_ht[0]))
        assert_true(ret2['act']['ht'] == ret6['act']['ht'] == min(self.sp_ht[1], self.vr_ht[1]))
        assert_true(ret3['act']['ht'] == ret7['act']['ht'] == min(self.sp_ht[2], self.vr_ht[2]))
        assert_true(ret4['act']['ht'] == ret8['act']['ht'] == min(self.sp_ht[3], self.vr_ht[3]))

        self.step.genStep("And keep alive time will be 1/3 of hold time")
        assert_true(ret1['act']['ka'] == ret5['act']['ka'] == int(min(self.sp_ht[0], self.vr_ht[0]) / 3))
        assert_true(ret2['act']['ka'] == ret6['act']['ka'] == int(min(self.sp_ht[1], self.vr_ht[1]) / 3))
        assert_true(ret3['act']['ka'] == ret7['act']['ka'] == int(min(self.sp_ht[2], self.vr_ht[2]) / 3))
        assert_true(ret4['act']['ka'] == ret8['act']['ka'] == int(min(self.sp_ht[3], self.vr_ht[3]) / 3))

    def modifyBGPConfig(self):
        self.step.genStep(("Downgrade to " + lab_credentials.get('ip_0312')))
        self.step.genStep("Install VXOA %s appliance on %s" % (self.vxoa_8152, self.sp_names[0]))
        self.updateApplianceByCLI(self.spsessions[0], self.image_8152)
        self.step.genStep("Get appliance %s installed system images and boot parameters" % self.sp_names[0])
        boot_var_s4 = self.BGPCli.getBootVar(self.spsessions[0])
        self.step.genStep("Verify appliance version %s has been installed" % self.vxoa_8152)
        assert_true(self.vxoa_8152 in boot_var_s4['partition'])
        self.step.genStep("Set next boot partition to new installed version and reboot")
        self.switchPartitionAndRebootAppliance(0, self.vxoa_8152, 1)
        self.step.genStep("Verify appliance %s version is %s after reboot" % (self.sp_names[0], self.vxoa_8152))
        current_version = getApplianceVersion(self.spsessions[0], 'full')
        assert_equal(current_version.strip(), self.vxoa_8152)

        # regain VRs session
        clearAllVRInfo(self.vrs)
        self.vrs = createSpecificVRInfo(self.vr_names)

        self.bgp_phase = 0
        self.configBGPOnSP()
        self.configSubnetOnSP()
        self.exchangeWaitTime()
        self.verifyBGPStatus()

    def after(self):
        self.step.genStep('Switch appliance to boot from init version: %s' % self.vxoa_init)
        self.switchPartitionAndRebootAppliance(0, self.vxoa_init)

    def test_ILRMTransitTimerDowngrade8152(self):
        self.systemVxoaBGPPhaseTwoTemp()