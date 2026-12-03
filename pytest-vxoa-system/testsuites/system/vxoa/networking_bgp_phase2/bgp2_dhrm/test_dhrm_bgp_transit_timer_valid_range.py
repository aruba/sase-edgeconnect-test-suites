import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_dhrm_common,
    pytest.mark.bgp2_dhrm_transit,
    pytest.mark.TestDHRMTransitTimerValidRange
]
class TestDHRMTransitTimerValidRange(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29885: DHRM, BGP-Branch-Transit, Play with timer values

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecve']
        # VRs
        self.vr_names = ['sqabgp3-VR10', 'sqabgp3-VR11']
        # config VR10 as iBGP
        self.nbr_asn[10] = self.bgp_asn[4]
        # Timer valid range should be 0 ~ 65535 and keep alive time will be 1/3 of hold time
        # The default Hold time is 90 seconds, and Keep-alive time is 30 seconds
        self.sp_ht = [60, 75, 90]
        self.sp_ka = [20, 25, 30]
        # The default Hold time is 180 seconds, and Keep-alive time is 60 seconds
        self.vr_ht = [66, 72, 99]
        self.vr_ka = [22, 24, 33]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[4], self.router_id[4], self.bgp_redistribute],
                'neighbor': [
                    [self.vr10_g2, self.nbr_asn[10], 'enable', self.bgp_med[0], self.bgp_tr, self.bgp_map[1],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_ka[0], self.sp_ht[0]],
                    [self.vr11_g2, self.nbr_asn[11], 'enable', self.bgp_med[1], self.bgp_tr, self.bgp_map[1],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_ka[1], self.sp_ht[1]],
                    [self.vr11_v3, self.nbr_asn[11], 'enable', self.bgp_med[2], self.bgp_tr, self.bgp_map[1],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_ka[2], self.sp_ht[2]]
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
                    [self.ecve_wan0, self.bgp_asn[4], self.bgp_pwd, self.vr_ka[0], self.vr_ht[0], 0]
                ],
                'subnet': self.user_subnet_on_vr[10]
            },
            '1': {
                'asn': self.nbr_asn[11],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[11],
                'metric': self.vr_bgp_med[11],
                'neighbor': [
                    [self.ecve_lan0, self.bgp_asn[4], self.bgp_pwd, self.vr_ka[1], self.vr_ht[1], 0],
                    [self.ecve_vn30, self.bgp_asn[4], self.bgp_pwd, self.vr_ka[2], self.vr_ht[2], 0]
                ],
                'subnet': self.user_subnet_on_vr[11]
            }
        }
        # Test Invalid Hold timer
        self.invalid_hold_timer = [
            ["-1", 'Value must be an integer between 0 and 65535'],
            ["65536", 'The Keep-alive time must be less than the Hold time'],
            [" ", "Incomplete command"]
        ]
        # Test Invalid Keep Alive timer
        self.invalid_ka_timer = [
            ["-1", 'The Keep-alive time must be less than the Hold time'],
            ["65536", 'Value must be an integer between 0 and 65535'],
            [" ", "Incomplete command"]
        ]
        # not support 821x
        self.support_821x = False

    def verifyBGPBehavior(self):
        self.step.genStep("Try to play with invalid hold timer")
        for ht in self.invalid_hold_timer:
            ret = self.spsessions[0].execute("bgp neighbor {} hold {}".format(self.vr10_g2, ht[0]))
            assert_true(ht[1].strip() in ret.strip())
            time.sleep(5)

        self.step.genStep("Try to play with invalid keep alive timer")
        for ka in self.invalid_ka_timer:
            ret = self.spsessions[0].execute("bgp neighbor {} ka {}".format(self.vr10_g2, ka[0]))
            assert_true(ka[1].strip() in ret.strip())
            time.sleep(5)

        self.step.genStep("Try play with valid Timer 0 - 65535, the Keep-alive time must be less than the Hold time")
        timer_ht = random.randint(0, 65535)
        timer_ka = random.randint(0, timer_ht)

        self.step.genStep("New Timer should be set without error: hold=%d, ka=%d" % (timer_ht, timer_ka))
        cmd_ht = "bgp neighbor %s hold %d" % (self.vr10_g2, timer_ht)
        ret = self.spsessions[0].execute(cmd_ht)
        assert_true(ret.strip() == cmd_ht.strip() or ret.strip() == "")

        cmd_ka = "bgp neighbor %s ka %d" % (self.vr10_g2, timer_ka)
        ret = self.spsessions[0].execute(cmd_ka)
        assert_true(ret.strip() == cmd_ka.strip() or ret.strip() == "")

        self.step.genStep("Admin DOWN and Admin UP BGP neighbor")
        self.spsessions[0].execute("bgp neighbor %s disable" % self.vr10_g2)
        time.sleep(5)
        self.spsessions[0].execute("bgp neighbor %s enable" % self.vr10_g2)
        time.sleep(5)
        self.verifyBGPStatus(0, self.vr10_g2, 'Established')

        self.step.genStep("Check the timers accepted on SP")
        ret1 = self.BGPCli.getBGPPeerTimers(self.spsessions[0], self.vr10_g2)
        assert_equal(ret1['cfg']['ka'], timer_ka)
        assert_equal(ret1['cfg']['ht'], timer_ht)

        self.step.genStep("Check the timers accepted on VRs")
        ret2 = getVRTimers(self.vrs[0]['vr_sess'], self.ecve_wan0)

        self.step.genStep("Lower hold timer of both should be accepted by both")
        assert_true(ret1['act']['ht'] == ret2['act']['ht'] == min(timer_ht, self.vr_ht[0]))

        self.step.genStep("And keep alive time will be 1/3 of hold time")
        # Verify after fixed VXOA-30426
        # assert_true(ret1['act']['ka'] == ret2['act']['ka'] == int(min(timer_ht, self.vr_ht[0])/3))

    def test_DHRMTransitTimerValidRange(self):
        self.systemVxoaBGPPhaseTwoTemp()