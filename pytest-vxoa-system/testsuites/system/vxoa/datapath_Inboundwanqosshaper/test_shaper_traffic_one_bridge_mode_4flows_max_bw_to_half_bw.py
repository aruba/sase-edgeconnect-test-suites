import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficOneFourFlowsMaxBwToHalfBwInBridgeMode
]
class TestShaperTrafficOneFourFlowsMaxBwToHalfBwInBridgeMode(SystemVxoaShaperTrafficOne, TestCase):
    """
    vxoa-3365:Shapper Traffic 1 interface - 4 flows to test Max System BW to 50% of max,in bridge mode.
    4 flows 1 interface to test Max System BW to 50% of max,in bridge mode.
    author: jhuang
    """

    def init(self):
        self.apps = ['aol','t_120','pcanywhere','cvs']
        self.ports = [5191,1503,5631,2401]
        self.tc = [1,2,3,4]
        self.tcBw = [40,30,20,10]
        self.expBw = [40,30,20,10]
        self.expModBw = [20,15,10,5]
        self.routeMap = [
            [10, 'aol', 'tunnel tunnel_1', 'pass-through'],
            [20, 't_120', 'tunnel tunnel_1', 'pass-through'],
            [30, 'pcanywhere', 'tunnel tunnel_1', 'pass-through'],
            [40, 'cvs', 'tunnel tunnel_1', 'pass-through']
        ]
        self.qosMap = [
            [10, 'aol', 1],
            [20, 't_120', 2],
            [30, 'pcanywhere', 3],
            [40, 'cvs', 4]
        ]
        self.reboot_required = True
        self.orig_deployment = None
        self.fTime = 150
        self.tTime = 120

    def test_ShaperTrafficOneFourFlowsMaxBwToHalfBwInBridgeMode(self):
        self.systemVxoaShaperTrafficOne()

        # Modify Max System BW to 50% of max and modify shaper page accordingly
        deployment = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deployment = copy.deepcopy(deployment)
        self.step.genStep("Get Original Deployment: %s" % str(deployment))
        deployment["sysConfig"]["maxBW"] = self.max_bw * 0.5
        deployment["sysConfig"]["maxInBW"] = self.max_bw * 0.5
        deployment["sysConfig"]["maxInBWEnabled"] = "true"
        ret = appliancePost(RestURL.DEPLOYMENT, deployment)
        self.step.genStep("Post new Deployment: %s" % str(deployment))
        self.step.genStep("Post new Deployment result: %s" % ret)

        # Reboot spa to clean traffic stats
        if self.reboot_required:
            self.reboot()
            self.spsessions[0] = ApplianceSession(self.sps[0])

        # Restart traffic sending
        self.sendFlows()

        # Stop traffic
        self.step.genStep("Stop traffic")
        abortSendTrafficsByTcpPerf(self.tgs[0], self.tgs[1])

        # Get traffic stats
        traffic_stats = getTcpPerfStats(self.tgs[0], self.ports)
        self.step.genInfo('getTcpPerfStats: %s' % traffic_stats)
        # Verify data rate
        self.step.genStep('Verify the correct traffic class data rate: %s' % self.expModBw)
        act_bws = []
        for num, fs in enumerate(traffic_stats):
            txAve = self.getTxAve(fs)
            act_bws.append(txAve)
            exp_bw = (self.max_bw * self.expModBw[num]) / 100
            self.step.genInfo("Flow Port: %s, TX_Ave: %s, Max_Bw: %s" % (self.ports[num], txAve, exp_bw))
            # Verify the traffic classes are reduced to 50% their previous rates.
            assert_true(act_bws[num] <= exp_bw)