import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import appliancehelper


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_dhrm_common,
    pytest.mark.bgp2_dhrm_transit,
    pytest.mark.TestDHRMTransitLocalPrefDowngrade8152
]
class TestDHRMTransitLocalPrefDowngrade8152(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29794: DHRM, BGP-Branch-Transit, Local preference, downgrade to <redacted-ip>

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
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.step.genStep("Local Preference should be advertised to iBGP peers")
        subnet_adv = getVRSpecifyRoute(self.vrs[1]['vr_sess'], self.bgp_on_sp['0']['subnet'][0])
        localpref_1 = 'localpref %s' % self.bgp_pref[1]
        localpref_2 = 'localpref %s' % self.bgp_pref[2]
        assert_true(localpref_1 in subnet_adv and localpref_2 in subnet_adv)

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

    def verifyBGPBehavior(self):
        self.step.genStep("After downgrade routes are advertised at the metric of 100")
        ret_1 = verifySPAdvLocalPref(self.vrs[1]['vr_sess'], self.ecve_lan0, self.bgp_pref[0])
        assert_true(ret_1)
        ret_2 = verifySPAdvLocalPref(self.vrs[1]['vr_sess'], self.ecve_vn30, self.bgp_pref[0])
        assert_true(ret_2)

    def after(self):
        self.step.genStep('Switch appliance to boot from init version: %s' % self.vxoa_init)
        self.switchPartitionAndRebootAppliance(0, self.vxoa_init)

    def test_DHRMTransitLocalPrefDowngrade8152(self):
        self.systemVxoaBGPPhaseTwoTemp()
