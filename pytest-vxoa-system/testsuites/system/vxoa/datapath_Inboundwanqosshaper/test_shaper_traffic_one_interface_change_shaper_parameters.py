import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficOneChangeShaperParameters
]
class TestShaperTrafficOneChangeShaperParameters(SystemVxoaShaperTrafficOne, TestCase):
    """
    vxoa-3392:Shaper Traffic 1 interface - Change shaper parameters,Inline Route mode
    Shaper Traffic 1 interface - Change shaper parameters while traffic is running,
    verify no loss of data and no crashing,Inline Route mode
    author: jhuang
    """

    def init(self):
        self.apps = ['default','real-time','interactive','best-effort']
        self.uda = [['aol','3par'],['t_120','yahoo_im'],['pcanywhere','pptp'],['cvs','citrix-ima']]
        self.ports = [5191,5781,1503,5001,5631,1723,2401,2513]
        self.tc = [1,2,3,4]
        self.tcBw = [30,30,20,20]
        self.expBw = [30,30,30,30,20,20,20,20]
        self.modBw = [10,70,10,10]
        self.expModBw = [10,10,70,70,10,10,10,10]
        self.routeMap = [
            [10, 'default', 'tunnel tunnel_1', 'pass-through'],
            [20, 'real-time', 'tunnel tunnel_1', 'pass-through'],
            [30, 'interactive', 'tunnel tunnel_1', 'pass-through'],
            [40, 'best-effort', 'tunnel tunnel_1', 'pass-through']
        ]
        self.qosMap = [
            [10, 'default', 1],
            [20, 'real-time', 2],
            [30, 'interactive', 3],
            [40, 'best-effort', 4]
        ]
        self.reboot_required = True
        self.fTime = 300
        self.tTime = 120
        self.skip_errors = True

    def test_ShaperTrafficOneChangeShaperParameters(self):
        self.systemVxoaShaperTrafficOne()

        # change shaper parameters while traffic is running
        self.step.genStep("Change shaper parameters while traffic is running")
        shaper_inbound_tc = 'shaper inbound wan traffic-class'
        for i, bw in enumerate(self.modBw):
            self.spsessions[0].execute("%s %s max-bandwidth %s" % (shaper_inbound_tc, self.tc[i], bw))
        self.spsessions[0].execute("show shaper configured")

        # wait to finish sending flows.
        ft = int(self.fTime) - int(self.tTime)
        self.step.genStep("Wait %s seconds to finish sending flows after changing shaper parameters" % ft)
        time.sleep(ft)

        # Verify no loss of data and no crashing.
        self.step.genStep("Verify no loss of data and no crashing")
        traffic_stats = getTcpPerfStats(self.tgs[0], self.ports)
        self.step.genInfo('getTcpPerfStats: %s' % traffic_stats)
        # Verify traffic class data rates should accord with the allocation.
        self.step.genStep('Verify the correct traffic class data rate are: %s' % self.modBw)
        act_bws = []
        for num, fs in enumerate(traffic_stats):
            txAve = self.getTxAve(fs, offset=0, reverse=1, limit=50)
            act_bws.append(txAve)
            exp_bw = (self.max_bw * self.expModBw[num]) / 100
            self.step.genInfo("Flow Port: %s, TX_Ave: %s, Max_Bw: %s" % (self.ports[num], txAve, exp_bw))
            assert_true(act_bws[num] <= exp_bw)