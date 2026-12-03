import pytest
from api.common.apmgm_dependency import *
from api.cli.flowscli import FlowsCli

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.test_traffic_passthrough
]
class TestTrafficPassthrough(FlowsCli, TestCase):
    """
    Test traffic can pass-through from LAN0 to WAN0 when Ecorg is set to Inline Router Mode,
    author: swu
    Testlink: vxoa-3100
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs = createAllTgInfos()
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.fCli = FlowsCli()
        self.step.genStep("Delete all unuseful route policies")
        deleteRoutePolicies(self.spsession)
        self.step.genStep("Add a new higher priority route policy Set Action to Pass-through")
        self.spsession.execute("route-map map1 10 match protocol ip any any")
        self.spsession.execute("route-map map1 10 set pass-through shaped")

    def testTrafficPassthrough(self):
        self.spsession.execute('active-flows reset-all')
        self.step.genStep("Send tcp traffic between tgs")
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], ['50001'], duration=10000)
        self.step.genStep("Send icmp traffic between tgs")
        pinging(self.tgs[0], self.tgs[1], params='-I eth1')
        self.step.genStep("Send udp traffic between tgs")
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], ['50002'], protocol='udp', duration=10000)
        time.sleep(5)
        self.step.genStep("Get flows data from cli")
        #assert_true(self.verifyFlowsCount(self.spsession, 3, ports=['50001', '0', '50002']))
        assert_true(self.fCli.verifyFlowsCount(self.spsession, 3, ports=['50001', '0', '50002'], src_ip=self.tgs[0]['datapath_ip'], dst_ip=self.tgs[1]['datapath_ip']))
        flows = self.getFlows(self.spsession, ports=['50001', '0', '50002'])

        actual_flow = []
        filtered_flows = [x for x in flows["Flows"] if str(x['tunnel']).lower() == str('pass-through').lower() or 'passthrough' in str(x['tunnel']).lower() and str(x['ip1']).lower() == self.tgs[0]['datapath_ip']]
        for item in filtered_flows:
            max = (item["ip1"] > item["ip2"] and item["ip1"] or item["ip2"])
            min = (item["ip1"] < item["ip2"] and item["ip1"] or item["ip2"])
            actual_flow.append([min, item["port2"], max, item["protocol"], item["tunnel"]])

        max = (self.tgs[0]['datapath_ip'] > self.tgs[1]['datapath_ip'] and self.tgs[0]['datapath_ip'] or self.tgs[1]['datapath_ip'])
        min = (self.tgs[0]['datapath_ip'] < self.tgs[1]['datapath_ip'] and self.tgs[0]['datapath_ip'] or self.tgs[1]['datapath_ip'])
        tunel = actual_flow[0][-1]
        if 'Passthrough' in tunel:
            expect_flow = [[min, '50001', max, 'tcp', '%s' % tunel],
                           [min, '0', max, 'icmp', '%s' % tunel],
                           [min, '50002', max, 'udp', '%s' % tunel]]
        else:
            expect_flow = [[min, '50001', max, 'tcp', 'pass-through'],
                           [min, '0', max, 'icmp', 'pass-through'],
                           [min, '50002', max, 'udp', 'pass-through']]

        self.step.genInfo("Actual flows: %s. Expected flows: %s" % (sorted(actual_flow), sorted(expect_flow)))
        assert_equal(sorted(actual_flow), sorted(expect_flow))

    def tearDown(self):
        try:
            self.step.genStep("Delete the created route policy")
            self.spsession.execute("no route-map map1 10")
            self.step.genStep("Close sp sessions")
            self.spsession.close()
            self.step.genStep("Cleanup")
            abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
            pingAbort(self.tgs[0])
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


