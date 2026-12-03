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
    pytest.mark.TestILRMTransitASPathDowngrade8152
]
class TestILRMTransitASPathDowngrade8152(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29941: ILRM 4 Port, BGP-Branch-Transit, downgrade to <redacted-ip>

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
        self.step.genStep("For iBGP AS-Path should not be appended")
        ret1 = verifyASPrependCount(self.vrs[0]['vr_sess'], self.ecva_wan0, self.bgp_asn[0], self.as_path[1], 'iBGP')
        assert_true(ret1)
        self.step.genStep("For eBGP AS-Path should be appended")
        ret2 = verifyASPrependCount(self.vrs[1]['vr_sess'], self.ecva_wan1, self.bgp_asn[0], self.as_path[2], 'eBGP')
        assert_true(ret2)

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

        self.step.genStep("Rules should be followed, no AS Path should be prepended")
        ret1 = verifyRouteAppendedWithASN(self.vrs[0]['vr_sess'], self.ecva_wan0, self.bgp_asn[0], 0, 'iBGP')
        assert_true(ret1)
        ret2 = verifyRouteAppendedWithASN(self.vrs[1]['vr_sess'], self.ecva_lan0, self.bgp_asn[0], 0, 'eBGP')
        assert_true(ret2)

    def after(self):
        self.step.genStep('Switch appliance to boot from init version: %s' % self.vxoa_init)
        self.switchPartitionAndRebootAppliance(0, self.vxoa_init)

    def test_ILRMTransitASPathDowngrade8152(self):
        self.systemVxoaBGPPhaseTwoTemp()