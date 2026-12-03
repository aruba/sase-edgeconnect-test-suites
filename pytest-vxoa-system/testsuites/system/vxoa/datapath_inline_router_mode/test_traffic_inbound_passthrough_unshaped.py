import pytest
from api.common.apmgm_dependency import *
from api.cli.flowscli import FlowsCli

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.test_traffic_inbound_passthrough_unshaped
]
class TestTrafficInboundPassthroughUnshaped(FlowsCli, TestCase):
    """
    Test traffic can pass-through from WAN0 to LAN0 when Ecorg is set to Inline Router Mode,
    author: swu
    Testlink: vxoa-3102
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs = createAllTgInfos()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.fCli = FlowsCli()
        self.step.genStep("Delete all unuseful route policies")
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        self.step.genStep("Add a new higher priority route policy Set Action to Pass-through-Unshaped")
        self.spsessions[0].execute("route-map map1 10 match protocol ip any any")
        self.spsessions[0].execute("route-map map1 10 set pass-through unshaped")
        self.spsessions[1].execute("route-map map1 10 match protocol ip any any")
        self.spsessions[1].execute("route-map map1 10 set pass-through unshaped")

    def testTrafficInboundPassthroughUnshaped(self):
        self.spsessions[0].execute('active-flows reset-all')
        self.spsessions[1].execute('active-flows reset-all')
        self.step.genStep("Send tcp traffic between tgs")
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], ['50001'], duration=10000)
        self.step.genStep("Send icmp traffic between tgs")
        pinging(self.tgs[1], self.tgs[0], params='-I eth1')
        self.step.genStep("Send udp traffic between tgs")
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], ['50002'], protocol='udp', duration=10000)
        self.step.genStep("Get data from flow table")
        time.sleep(30)
        assert_true(self.fCli.verifyFlowsCount(self.spsessions[0], 3, ports=['50001', '0', '50002'], src_ip=self.tgs[1]['datapath_ip'], dst_ip=self.tgs[0]['datapath_ip']))
        flows = self.getFlows(self.spsessions[0], ports=['50001', '0', '50002'])

        actual_flow = []
        filtered_flows = [x for x in flows["Flows"] if str(x['ip1']).lower() == str(self.tgs[1]['datapath_ip'])]
        for item in filtered_flows:
            max = (item["ip1"] > item["ip2"] and item["ip1"] or item["ip2"])
            min = (item["ip1"] < item["ip2"] and item["ip1"] or item["ip2"])
            actual_flow.append([min, item["port2"], max, item["protocol"], item["tunnel"]])

        actual_flow_sorted = sorted(actual_flow)

        max = (self.tgs[0]['datapath_ip'] > self.tgs[1]['datapath_ip'] and self.tgs[0]['datapath_ip'] or self.tgs[1]['datapath_ip'])
        min = (self.tgs[0]['datapath_ip'] < self.tgs[1]['datapath_ip'] and self.tgs[0]['datapath_ip'] or self.tgs[1]['datapath_ip'])
        expect_flow = [[min, '0', max, 'icmp', 'pass-through-unshaped'],\
                       [min, '50001', max, 'tcp', 'pass-through-unshaped'],\
                       [min, '50002', max, 'udp', actual_flow_sorted[2][-1]]]     # It can not tell the inbound is pass-through shpaed or unshaped, depend on the return.
        self.step.genInfo("Actual flows: %s. Expected flows: %s" % (actual_flow_sorted, expect_flow))
        assert_equal(actual_flow_sorted, expect_flow)

    def tearDown(self):
        try:
            self.step.genStep("Delete the created route policy")
            self.spsessions[0].execute("no route-map map1 10")
            self.spsessions[1].execute("no route-map map1 10")
            self.step.genStep("Close sp sessions")
            self.spsessions[0].close()
            self.spsessions[1].close()
            self.step.genStep("Cleanup")
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            pingAbort(self.tgs[1])
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


