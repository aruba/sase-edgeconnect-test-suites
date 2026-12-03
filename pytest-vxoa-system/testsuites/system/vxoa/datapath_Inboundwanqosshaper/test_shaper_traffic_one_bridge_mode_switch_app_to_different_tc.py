import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficOneSwitchAppToDifferentTCInBridgeMode
]
class TestShaperTrafficOneSwitchAppToDifferentTCInBridgeMode(SystemVxoaShaperTrafficOne, TestCase):
    """
    vxoa-3385:Shapper Traffic 1 interface - Switch application to a different traffic class,in bridge mode.
    Switch application to a different traffic class, verify the traffic rates are changed,in bridge mode.
    author: jhuang
    """

    def init(self):
        self.ports = [5197,1481]
        self.apps = ['real-time','interactive']
        self.applications = ['8x8', 'airs']
        self.uda = [['8x8','airs'],[],['8x8'],['airs']]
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
        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")

    def test_ShaperTrafficOneSwitchAppToDifferentTCInBridgeMode(self):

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
        self.beyond9520 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0441')))
        if self.beyond9520:
            # made changes as per VXOA-77057: "LAN RX" columns are missing in CLI command output "show tunnel tunnel_1 stats traffic-class".
            # Verify real-time 'WAN TX' column should have data
            assert_true(int(lines[6].split()[3]) > 0)
            # Verify interactive 'WAN TX' column should have data
            assert_true(int(lines[7].split()[3]) > 0)
        else:
            # Verify real-time 'WAN TX' column should have data
            assert_true(int(lines[6].split()[-7]) > 0)
            # Verify interactive 'WAN TX' column should have data
            assert_true(int(lines[7].split()[-7]) > 0)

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
            txAve = self.getTxAve(fs, offset=0, reverse=1, limit=10)
            act_bws.append(txAve)
            exp_bw = (self.max_bw * self.expModBw[num]) / 100
            self.step.genInfo("Flow Port: %s, TX_Ave: %s, Max_Bw: %s" % (self.ports[num], txAve, exp_bw))
            # The interactive traffic class data rate is about 800k
            assert_true(act_bws[num] <= exp_bw)