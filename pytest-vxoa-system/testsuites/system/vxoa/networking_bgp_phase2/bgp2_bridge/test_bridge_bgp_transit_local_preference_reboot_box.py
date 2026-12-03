import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_bridge_common,
    pytest.mark.bgp2_bridge_transit,
    pytest.mark.TestBridgeTransitLocalPrefRebootBox
]
class TestBridgeTransitLocalPrefRebootBox(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29754: Bridge 4 Port, BGP-Branch-Transit, Local preference, reboot box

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
        # Skip to check errors in messages log file when case involved with appliance reboot
        self.skip_errors = True

    def verifyBGPAdvertise(self):
        self.step.genStep("Local Preference should be advertised to iBGP peer")
        subnet_adv_13 = getVRSpecifyRoute(self.vrs[1]['vr_sess'], self.bgp_on_sp['0']['subnet'][0])
        localpref_13 = 'localpref %s' % self.bgp_pref[2]
        assert_true(localpref_13 in subnet_adv_13)

    def modifyBGPConfig(self):
        self.step.genStep("Get BGP Config before reboot")
        self.bgp_cfg_old = sorted(self.BGPCli.getBGPConfig(self.spsessions[0]))
        self.step.genInfo("BGP Old Config: %s" % self.bgp_cfg_old)

        self.step.genStep("Reboot SP appliance")
        self.spsessions[0].execute('wr m')
        self.spsessions[0].execute('reboot')
        session.waitForAppliancesToReboot([self.spsessions[0]], final_wait=90)
        self.step.genStep("Regain appliance session")
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def verifyBGPBehavior(self):
        self.step.genStep("Get BGP Config after reboot")
        self.bgp_cfg_new = sorted(self.BGPCli.getBGPConfig(self.spsessions[0]))
        self.step.genInfo("BGP New Config: %s" % self.bgp_cfg_new)

        self.step.genStep("Soft reboot, configuration retained once appliance is up")
        assert_equal(self.bgp_cfg_old, self.bgp_cfg_new)

        self.exchangeWaitTime()
        self.verifyBGPStatus()
        self.verifyBGPAdvertise()

    def test_BridgeTransitLocalPrefRebootBox(self):
        self.systemVxoaBGPPhaseTwoTemp()