import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_bridge_common,
    pytest.mark.bgp2_bridge_transit,
    pytest.mark.TestBridgeTransitTimerUpdatedAfterEstablished
]
class TestBridgeTransitTimerUpdatedAfterEstablished(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29868: Bridge 4 Port, BGP-Branch-Transit, change values after bgp established

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvf']
        # VRs
        self.vr_names = ['sqabgp3-VR12', 'sqabgp3-VR13']
        # config VR13 as iBGP
        self.nbr_asn[13] = self.bgp_asn[5]
        # Timer valid range should be 0 ~ 65535 and keep alive time will be 1/3 of hold time
        # The default Hold time is 90 seconds, and Keep-alive time is 30 seconds
        self.sp_ht = [60, 75, 90]
        self.sp_ka = [20, 25, 30]
        # The default Hold time is 180 seconds, and Keep-alive time is 60 seconds
        self.vr_ht = [66, 72, 99]
        self.vr_ka = [22, 24, 33]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[5], self.router_id[5], self.bgp_redistribute],
                'neighbor': [
                    [self.vr12_g2, self.nbr_asn[12], 'enable', self.bgp_med[0], self.bgp_tr, self.bgp_map[1],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_ka[0], self.sp_ht[0]],
                    [self.vr13_g2, self.nbr_asn[13], 'enable', self.bgp_med[1], self.bgp_tr, self.bgp_map[1],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_ka[1], self.sp_ht[1]]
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
                    [self.ecvf_bvi0, self.bgp_asn[5], self.bgp_pwd, self.vr_ka[0], self.vr_ht[0], 0]
                ],
                'subnet': self.user_subnet_on_vr[12]
            },
            '1': {
                'asn': self.nbr_asn[13],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[13],
                'metric': self.vr_bgp_med[13],
                'neighbor': [
                    [self.ecvf_bvi1, self.bgp_asn[5], self.bgp_pwd, self.vr_ka[1], self.vr_ht[1], 0]
                ],
                'subnet': self.user_subnet_on_vr[13]
            }
        }

    def verifyBGPAdvertise(self):
        self.step.genStep("Configure different BGP timers on SP and VRs")

        self.step.genStep("Check the timers accepted on SP")
        ret1 = self.BGPCli.getBGPPeerTimers(self.spsessions[0], self.vr12_g2)
        assert_equal(ret1['cfg']['ka'], self.sp_ka[0])
        assert_equal(ret1['cfg']['ht'], self.sp_ht[0])

        ret2 = self.BGPCli.getBGPPeerTimers(self.spsessions[0], self.vr13_g2)
        assert_equal(ret2['cfg']['ka'], self.sp_ka[1])
        assert_equal(ret2['cfg']['ht'], self.sp_ht[1])

        self.step.genStep("Check the timers accepted on VRs")
        ret3 = getVRTimers(self.vrs[0]['vr_sess'], self.ecvf_bvi0)
        assert_equal(ret3['cfg']['ka'], self.vr_ka[0])
        assert_equal(ret3['cfg']['ht'], self.vr_ht[0])

        ret4 = getVRTimers(self.vrs[1]['vr_sess'], self.ecvf_bvi1)
        assert_equal(ret4['cfg']['ka'], self.vr_ka[1])
        assert_equal(ret4['cfg']['ht'], self.vr_ht[1])

        self.step.genStep("Lower hold timer of both should be accepted by both")
        assert_true(ret1['act']['ht'] == ret3['act']['ht'] == min(self.sp_ht[0], self.vr_ht[0]))
        assert_true(ret2['act']['ht'] == ret4['act']['ht'] == min(self.sp_ht[1], self.vr_ht[1]))

        self.step.genStep("And keep alive time will be 1/3 of hold time")
        assert_true(ret1['act']['ka'] == ret3['act']['ka'] == int(min(self.sp_ht[0], self.vr_ht[0]) / 3))
        assert_true(ret2['act']['ka'] == ret4['act']['ka'] == int(min(self.sp_ht[1], self.vr_ht[1]) / 3))

    def modifyBGPConfig(self):
        self.step.genStep("Try play with valid Timer 0 - 65535, the Keep-alive time must be less than the Hold time")
        timer_ht = random.randint(0, 65535)
        timer_ka = random.randint(0, int(timer_ht/3))

        self.step.genStep("Get old active keep alive and hold time")
        ret_old = self.BGPCli.getBGPPeerTimers(self.spsessions[0], self.vr12_g2)
        old_act_ka = ret_old['act']['ka']
        old_act_ht = ret_old['act']['ht']
        self.step.genStep("old_act_ka: %s, old_act_ht: %s" % (old_act_ka, old_act_ht))

        self.step.genStep("New Timer should be set without error: hold=%d, ka=%d" % (timer_ht, timer_ka))
        self.BGPCli.configBGPPeerTimers(self.spsessions[0], self.vr12_g2, timer_ht, timer_ka)
        self.exchangeWaitTime(30)

        self.step.genStep("Check Timers before flapping BGP session")
        ret3 = self.BGPCli.getBGPPeerTimers(self.spsessions[0], self.vr12_g2)

        self.step.genStep("Active Timers should not change before flapping BGP session")
        assert_equal(ret3['act']['ka'], old_act_ka)
        assert_equal(ret3['act']['ht'], old_act_ht)

        self.step.genStep("Flap BGP Peer Connection")
        self.BGPCli.flapBGPPeerConnection(self.spsessions[0], self.vr12_g2)
        self.exchangeWaitTime(30)
        self.verifyBGPStatus(0, self.vr12_g2, 'Established')

        self.step.genStep("Check Timers after flapping BGP session")
        ret4 = self.BGPCli.getBGPPeerTimers(self.spsessions[0], self.vr12_g2)

        self.step.genStep("Config Timers should be changed after flapping BGP session")
        assert_equal(ret4['cfg']['ka'], timer_ka)
        assert_equal(ret4['cfg']['ht'], timer_ht)

        self.step.genStep("Active Timers should be changed after flapping BGP session")
        min_ka = min(int(timer_ht / 3), int(self.vr_ht[0] / 3), int(timer_ka / 2), self.vr_ka[0])
        self.step.genInfo("min_ka: %s, act_ka: %s" % (min_ka, ret4['act']['ka']))
        assert_true(ret4['act']['ka'] <= min_ka)
        min_ht = min(timer_ht, self.vr_ht[0])
        self.step.genInfo("min_ht: %s, act_ht: %s" % (min_ht, ret4['act']['ht']))
        assert_equal(ret4['act']['ht'], min_ht)

    def test_BridgeTransitTimerUpdatedAfterEstablished(self):
        self.systemVxoaBGPPhaseTwoTemp()