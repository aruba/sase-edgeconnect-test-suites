import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.sanity_quick_test_ILRM,
    pytest.mark.TestOptMapPoliciesWithDifferentPriority_ILRM,
    pytest.mark.skip()
]


class TestOptPoliciesWithDifferentPriority(FlowsHelpers, TestCase):
    """
    vxoa-2927:Verify basic opt map
    vxoa-2929:Verify nm disabled with an opt policy
    vxoa-2930:Verify opt map default policy
    author: Natasha/Santhosh
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs_name = ['TGA', 'TGB']
        if self.tgs_name: self.tg_info = createSpecificTgInfos(self.tgs_name, 'full')
        # self.tg_info = createAllTgInfos()
        for i in range(0, len(self.tg_info)):
            self.tg_info[i]['datapath_ip'] = self.tb_para["%s-ETH1" % self.tgs_name[i]]
        self.tga = self.tg_info[0]
        self.tgb = self.tg_info[1]
        self.skip_errors = False if os.getenv("SKIP_ERRORS") == 'FALSE' else True
        # default Network Memory changed from 'balanced' to 'minimize latency' from 9.7.x+ and master builds (0.0.0.0_x)
        self.beyond970 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0446')))
        self.step.genStep(("Appliance version >= " + lab_credentials.get('ip_0446') + ": %s") % self.beyond970)

    def verifyFlow1(self, pri, nm):
        self.step.genStep('Verify flow table is empty.')
        assert_true(self.verifyFlowsCount(0, ports=self.drive_data['port']))
        time.sleep(10)
        self.step.genStep('Send tcp traffic and verify flow is displayed.')
        sendTrafficsOnPortsByIperf(self.tgb, self.tga, self.port)
        assert_true(self.verifyFlowsCount(1, ports=self.drive_data['port']))
        self.step.genStep(
            'Check flow detail, verify the flow is using the rule with priority "%s" and network memory is "%s".' % (
                pri, nm))
        flow_details = self.getFlowDetailRest(val=self.port[0])

        if "Optimization" in list(flow_details['General'].keys()):
            detail = flow_details['General']['Optimization']
        if "Optimization" in list(flow_details.keys()):
            detail = flow_details['Optimization']['Optimization']
        assert_equal(detail['Priority in Map'], pri)
        actual_nm = detail['Network Memory'].lower()
        # self.beyond970 is True if appliance version >= <redacted-ip> (includes master builds 0.0.0.0_x)
        self.step.genStep(
            "Network Memory check: actual='%s', drivedata_nm='%s', beyond970=%s" % (actual_nm, nm, self.beyond970))
        if nm.lower() in ["minimize latency", "balanced"]:
            if self.beyond970:
                expected_nm = "minimize latency"
            else:
                expected_nm = "balanced"
            self.step.genStep("Asserting Network Memory: actual='%s' == expected='%s'" % (actual_nm, expected_nm))
            assert_equal(actual_nm, expected_nm)
        else:
            assert_equal(actual_nm, nm.lower())
        self.step.genStep('Stop traffic.')
        abortSendTrafficsByIperf(self.tgb, self.tga)
        time.sleep(10)

    def test_OptMapPoliciesWithDifferentPriority_ILRM(self):
        self.configOrchTunnels()
        self.port = self.drive_data['port']
        pri = self.drive_data['priority']
        nm = self.drive_data['network_memory']
        # enable boost license
        self.spsession.execute("system eclicense boost bandwidth 4000")
        self.spsession.execute("system eclicense boost enable")
        self.spsession.execute("system eclicense plus enable")

        # vxoa-2927:Verify basic opt map
        self.step.genStep('Go to Optimization Policies page.')
        deleteOptPolicies(self.spsession)
        self.step.genStep('Add rule with Priority "%s", Network Memory "%s".' % (pri[0], nm[0]))
        self.spsession.execute("opt-map map1 %s match protocol ip any any" % pri[0])
        self.spsession.execute("opt-map map1 %s set network-memory max-reduction" % pri[0])
        self.step.genStep('Add another rule with Priority "%s", Network Memory "%s".' % (pri[1], nm[1]))
        self.spsession.execute("opt-map map1 %s match protocol ip any any" % pri[1])
        self.spsession.execute("opt-map map1 %s set network-memory disable" % pri[1])
        time.sleep(20)
        self.verifyFlow1(pri[0], nm[0])

        # vxoa-2929:Verify nm disabled with an opt policy
        self.step.genStep("Change the first rule's prioritiy from '%s' to '%s'." % (pri[0], pri[2]))
        self.spsession.execute("no opt-map map1 %s" % pri[0])
        self.spsession.execute("opt-map map1 %s match protocol ip any any" % pri[2])
        self.spsession.execute("opt-map map1 %s set network-memory max-reduction" % pri[2])

        self.verifyFlow1(pri[1], nm[1])

        # vxoa-2930:Verify opt map default policy
        self.step.genStep('Delete all optimization policies.')
        deleteOptPolicies(self.spsession)

        self.step.genStep(
            'Verify the flow takes the default policy and verify the flow takes proper network memory value.')
        self.verifyFlow1(pri[3], nm[2])

    def tearDown(self):
        try:
            abortSendTrafficsByIperf(self.tgb, self.tga)
            clearAllTgInfos(self.tg_info)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.execute("write memory")
            self.spsession.close()

    def configOrchTunnels(self):
        self.step.genStep(
            "Create a passthrough tunnel that is exepected to be created when the appliances are discovered by Orch")
        interface = ["LAN0", "WAN0"]
        for i, session in enumerate(self.spsessions):
            if "ECVA" in self.spsessions[i].hostname:
                appliance = "ECVA"
            else:
                appliance = "ECVB"
            for j, intf in enumerate(interface, start=1):
                cmd = [
                    f'interface tunnel passThrough_{j} create {self.tb_para[f"{appliance}-{intf}"]} 0.0.0.0 100 auto no_encap',
                    f'interface tunnel passThrough_{j} admin up',
                    f'interface tunnel passThrough_{j} alias Passthrough_{intf.lower()}',
                    f'interface tunnel passThrough_{j} control-packet dscp be',
                    f'interface tunnel passThrough_{j} gms-marked',
                    f'interface tunnel passThrough_{j} gre-protocol 2048',
                    f'interface tunnel passThrough_{j} max-bandwidth 0',
                    f'interface tunnel passThrough_{j} nat-mode none',
                    f'interface tunnel passThrough_{j} packet coalesce enable',
                    f'interface tunnel passThrough_{j} packet coalesce wait 0',
                    f'interface tunnel passThrough_{j} packet fec disable',
                    f'interface tunnel passThrough_{j} packet fec ratio 1:10',
                    f'interface tunnel passThrough_{j} packet reorder wait 100',
                    f'interface tunnel passThrough_{j} peer-name unassigned',
                    f'interface tunnel passThrough_{j} tag-name {intf.lower()}',
                    f'interface tunnel passThrough_{j} threshold fastfail disable',
                    f'interface tunnel passThrough_{j} threshold fastfail-wait base-ms 150',
                    f'interface tunnel passThrough_{j} threshold fastfail-wait rtt-x 2',
                    f'interface tunnel passThrough_{j} threshold jitter 0',
                    f'interface tunnel passThrough_{j} threshold latency 0',
                    f'interface tunnel passThrough_{j} threshold loss 0.000000',
                    f'interface tunnel passThrough_{j} threshold retry-count 30',
                    f'interface tunnel passThrough_{j} udp-flow 256',
                    f'interface tunnel passThrough_{j} udp-port 4163']
            list([session.execute(x, timeout=60) for x in cmd])
            session.execute("write mem")
        time.sleep(20)
