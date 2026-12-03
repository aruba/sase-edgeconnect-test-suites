import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficOneSwitchAppToDifferentTC
]
class TestShaperTrafficOneSwitchAppToDifferentTC(SystemVxoaShaperTrafficOne, TestCase):
    """
    vxoa-3396:Shaper Traffic 1 interface - Switch application to a different traffic class,inline Route mode
    Shaper Traffic 1 interface - Switch application to a different traffic class,
    verify the traffic rates are changed, inline Route mode
    author: jhuang
    """

    def init(self):
        self.ports = [5005,2481]
        self.apps = ['real-time','interactive']
        self.uda = [['t_120','oracle'],[],['t_120'],['oracle']]
        self.tc = [2,3]
        self.tcBw = [80,20]
        self.expBw = [80,80]
        self.expModBw = [80,20]
        self.routeMap = [
            [10, 'real-time', 'tunnel tunnel_1', 'pass-through'],
            [20, 'interactive', 'tunnel tunnel_1', 'pass-through']
        ]
        self.qosMap = [
            [10, 'real-time', 2],
            [20, 'interactive', 3]
        ]
        self.reboot_required = True
        self.skip_errors = True
        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")

    def test_ShaperTrafficOneSwitchAppToDifferentTC(self):
        self.systemVxoaShaperTrafficOne()

        if self.beyond818:
            pass
        else:
            # Switch oracle from the realtime group to the interactive group
            self.step.genStep("Switch oracle from the realtime group to the interactive group")
            self.modAppGroups["data"][self.apps[0]] = {}
            self.modAppGroups["data"][self.apps[1]] = {}
            for app in self.uda[2]:
                self.modAppGroups["data"][self.apps[0]][app] = app
            for app in self.uda[3]:
                self.modAppGroups["data"][self.apps[1]][app] = app
            self.step.genInfo('Modified user defined application groups: %s' % str(self.modAppGroups))
            ret = appliancePost(RestURL.USER_APP_GROUPS, self.modAppGroups)
            self.step.genInfo(ret)

        # Reboot spa to clean traffic stats
        if self.reboot_required:
            self.reboot()
            self.spsessions[0] = ApplianceSession(self.sps[0])

        # Restart traffic sending
        self.sendFlows()

        # Verify the application moves to the interactive traffic class data rate,
        # After a few moments the the data rate slows to 20%. The realtime data rate will slide down.
        tnStats = self.spsessions[0].execute('show tunnel tunnel_1 stats traffic-class')
        lines = tnStats.split("\r\n")
        self.step.genInfo("lines: %s" % lines)
        # Verify real-time 'WAN TX' column should have data
        # assert_true(int(lines[6].split()[-3]) > 0)
        assert_true(int(lines[6].split()[4]) > 0)   # updated - <redacted-ip> WAN TX field at index 4 instead of -3
        # Verify interactive 'WAN TX' column should have data
        # assert_true(int(lines[7].split()[-3]) > 0)
        assert_true(int(lines[7].split()[4]) > 0)   # updated - <redacted-ip> WAN TX field at index 4 instead of -3

        # Wait to finish sending flows.
        ft = int(self.fTime) - int(self.tTime)
        self.step.genStep("Wait %s seconds to finish sending flows" % ft)
        time.sleep(ft)

        # Get traffic stats
        traffic_stats = getTcpPerfStats(self.tgs[0], self.ports)
        self.step.genInfo('getTcpPerfStats: %s' % traffic_stats)
        # Verify data rate
        self.step.genStep('Verify the correct traffic class data rate: %s' % self.expModBw)
        act_bws = []
        for num, fs in enumerate(traffic_stats):
            txAve = self.getTxAve(fs, offset=0, reverse=1, limit=50)
            act_bws.append(txAve)
            exp_bw = (self.max_bw * self.expModBw[num]) / 100
            self.step.genInfo("Flow Port: %s, TX_Ave: %s, Max_Bw: %s" % (self.ports[num], txAve, exp_bw))
            # The interactive traffic class data rate is about 800k
            assert_true(act_bws[num] <= exp_bw)