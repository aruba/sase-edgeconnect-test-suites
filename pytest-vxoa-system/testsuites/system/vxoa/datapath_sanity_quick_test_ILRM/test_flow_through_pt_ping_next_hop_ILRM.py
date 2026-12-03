import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.sanity_quick_test_ILRM,
    pytest.mark.test_flow_through_pt_ping_next_hop_ILRM
]
class TestflowthroughptpingnexthopILRM(FlowsHelpers,TestCase):
    """
    VXOA: Verify ping to next hop (Validating scenario VXOA-69623)
    author: Natasha
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.step.genStep("Setup: Create appliances sessions.")
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genStep("Setup: Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.tgs_name = ['TGA', 'TGB']
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        for i in range(0, len(self.tgs)):
            self.tgs[i]['datapath_ip'] = self.tb_para["%s-ETH1" % self.tgs_name[i]]
        self.tga = self.tgs[0]
        self.tgb = self.tgs[1]
        self.skip_errors = False if os.getenv("SKIP_ERRORS") == 'FALSE' else True

    def test_flow_through_pt_ping_next_hop_ILRM(self):
        self.configOrchTunnels()
        pingAbort(self.tgs[0])
        self.step.genStep("Reset all active flows")
        self.spsessions[0].execute('active-flows reset-all')
        time.sleep(10)
        self.tgs[0]['tgsess'].execute("ping %s -c 9000 &" % self.tb_para['ECVA-LAN0'])
        time.sleep(50)
        tunnel_name = "pass-through"
        self.__verifyFlows('icmp', tunnel_name, self.sps[0])

    def __verifyFlows(self, protocol, tunnel, spsession):
        self.step.genStep("Verify one %s flow(src IP: %s, dst IP: %s) is sent through tunnel %s." % (protocol, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], tunnel))
        flows = applianceGetBySp(RestURL.FLOWS, spsession)['flows']
        self.step.genInfo("Raw flows rest data: %s." % flows)
        if spsession == self.sps[1]:
            flows = [x for x in flows if sorted([self.tgs[0]['datapath_ip'], self.tb_para['ECVA-LAN0']]) == sorted([x[9], x[16]]) and protocol == x[26] and tunnel in x[28]]
        else:
            flows = [x for x in flows if sorted([self.tgs[0]['datapath_ip'], self.tb_para['ECVA-LAN0']]) == sorted([x[9], x[16]]) and protocol == x[26] and tunnel in x[27]]
        self.step.genInfo("Filtered flows rest data: %s." % flows)
        num = len(flows)
        assert_equal(num, 1, "%s %s flow is found, the number of the flow should be 1." % (num, protocol))

    def tearDown(self):
        try:
            pingAbort(self.tgs[0])
            self.step.genStep("Restore settings.")
            self.step.genStep("Delete all tunnels and create the default one.")
            deleteTunnel(self.spsessions)
            cmds = ["no qos-map map1 20001","no qos-map map1 20000","no route-map map1 20001","no route-map map1 20000",
                    "no route-map map1 20000","no access-list Overlay_catchall"]
            list([self.spsessions[0].execute(x, timeout=60) for x in cmds])
            list([self.spsessions[1].execute(x, timeout=60) for x in cmds])
            time.sleep(60)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def configOrchTunnels(self):
        self.step.genStep("Create a passthrough tunnel that is exepected to be created when the appliances are discovered by Orch")
        interface = ["LAN0", "WAN0"]
        for i, session in enumerate(self.spsessions):
            if "ECVA" in self.spsessions[i].hostname:
                appliance = "ECVA"
            else:
                appliance = "ECVB"
            for j, intf in enumerate(interface, start=1):
                cmd = [f'interface tunnel passThrough_{j} create {self.tb_para[f"{appliance}-{intf}"]} 0.0.0.0 100 auto no_encap',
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
