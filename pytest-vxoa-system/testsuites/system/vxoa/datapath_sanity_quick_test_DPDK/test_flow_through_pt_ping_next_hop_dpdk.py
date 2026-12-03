import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.sanity_quick_test_dpdk,
    pytest.mark.test_flow_through_pt_ping_next_hop_dpdk
]
class test_flow_through_pt_ping_next_hop_dpdk(FlowsHelpers,TestCase):
    """
    VXOA: Verify ping to next hop (Validating scenario VXOA-69623)
    Validates end-to-end ICMP ping request and reply packets from TGA to ECVA LAN0.
    Also verifies ARP resolution is successful to catch LAN-side ARP failures (DPDK defect).
    author: Natasha

    STEPS:
    1. Setup appliance sessions, TG sessions and delete all existing tunnels
    2. Configure passthrough orchestration tunnels on both ECVA and ECVB
    3. Abort any existing ping sessions on TGA
    4. Send warm-up pings to trigger ARP resolution (first packet may fail due to ARP)
    5. Reset all active flows on ECVA
    6. Send 90 ICMP ping packets from TGA (eth1) to ECVA LAN0
    7. Validate packet loss is within acceptable range (up to 20% due to ARP resolution)
    8. Verify at least one ICMP flow exists in the flow table for the ping session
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

    def test_flow_through_pt_ping_next_hop_dpdk(self):
        self.configOrchTunnels()
        pingAbort(self.tgs[0])

        # Step 4: Send warm-up pings to trigger ARP resolution (first packet may fail due to ARP)
        self.step.genStep("Send warm-up pings to %s to trigger ARP resolution" % self.tb_para['ECVA-LAN0'])
        self.tgs[0]['tgsess'].execute("ping %s -I eth1 -c 3 -W 2" % self.tb_para['ECVA-LAN0'])
        time.sleep(3)

        # Step 5: Reset all active flows
        self.step.genStep("Reset all active flows")
        self.spsessions[0].execute('active-flows reset-all')
        time.sleep(10)

        # Step 6: Send 90 ICMP ping packets from TGA to ECVA LAN0
        self.step.genStep("Send 90 ICMP ping packets from TGA (eth1) to ECVA LAN0 %s" % self.tb_para['ECVA-LAN0'])
        out1 = self.tgs[0]['tgsess'].execute("ping %s -I eth1 -c 90 -i 0" % self.tb_para['ECVA-LAN0'])
        time.sleep(30)
        self.step.genInfo("Ping output: %s" % out1)

        # Step 7: Validate packet loss is within acceptable range (up to 20% acceptable due to ARP resolution)
        self.step.genStep("Validate end-to-end ICMP ping request and reply - expect <= 20%% packet loss")
        loss_match = re.search(r'(\d+)%\s+packet\s+loss', out1)
        assert_true(loss_match is not None,
                     "Ping output could not be parsed. Output: %s" % out1)
        loss_pct = int(loss_match.group(1))
        self.step.genInfo("Ping packet loss: %d%%" % loss_pct)
        assert_true(loss_pct <= 20,
                     "End-to-end ping FAILED. Packet loss %d%% exceeds acceptable 20%%. "
                     "Possible ARP failure on LAN side (DPDK defect). Output: %s" % (loss_pct, out1))
        self.step.genInfo("End-to-end ping validation PASSED: %d%% packet loss (within 20%% threshold)" % loss_pct)

        # Step 8: Verify ICMP flow exists in flow table
        self.step.genStep("Verify ICMP flow exists in flow table")
        self.__verifyFlows('icmp', 'pass-through', self.sps[0])

    def __verifyFlows(self, protocol, tunnel, spsession):
        self.step.genStep("Verify one %s flow(src IP: %s, dst IP: %s) is sent through tunnel %s." % (protocol, self.tgs[0]['datapath_ip'], self.tb_para['ECVA-LAN0'], tunnel))
        flows = applianceGetBySp(RestURL.FLOWS, spsession)['flows']
        self.step.genInfo("Raw flows rest data: %s." % flows)
        flows = [x for x in flows if sorted([self.tgs[0]['datapath_ip'], self.tb_para['ECVA-LAN0']]) == sorted([x[9], x[16]]) and protocol == x[26] and tunnel in x[27]]
        self.step.genInfo("Filtered flows rest data: %s." % flows)
        num = len(flows)
        assert_true(num >= 1, "%s %s flow(s) found. Expected at least 1 ICMP flow to confirm end-to-end connectivity." % (num, protocol))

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
