import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.sanity_quick_test_dpdk,
    pytest.mark.test_iperf_from_tga_to_ecva_lan0_dpdk
]
class test_iperf_from_tga_to_ecva_lan0_dpdk(FlowsHelpers,TestCase):
    """
    VXOA: iperf tga to ecva lan0
    Validates end-to-end UDP iperf connectivity from TGA to ECVA LAN0.
    Also verifies ARP resolution and ICMP reachability before iperf to catch LAN-side ARP failures (DPDK defect).
    author: Natasha

    STEPS:
    1. Setup appliance sessions, TG sessions and delete all existing tunnels
    2. Configure passthrough orchestration tunnels on both ECVA and ECVB
    3. Verify ARP resolution for ECVA-LAN0 from TGA
    4. Verify ICMP reachability (ping) from TGA to ECVA LAN0 before iperf
    5. Reset all active flows on ECVA
    6. Start iperf server on TGA (port 2012)
    7. Start iperf client on ECVA LAN0 binding to ECVA-LAN0 IP (UDP, 90s)
    8. Verify UDP flow exists in flow table through pass-through tunnel
    9. Switch ECVA back to CLI mode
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

    def test_iperf_from_tga_to_ecva_lan0_dpdk(self):
        self.configOrchTunnels()

        # Step 3: Verify ARP resolution for ECVA-LAN0 from TGA
        self.step.genStep("Verify ARP resolution for %s from TGA" % self.tb_para['ECVA-LAN0'])
        arp_output = self.tgs[0]['tgsess'].execute("arping -c 3 -I eth1 %s" % self.tb_para['ECVA-LAN0'])
        self.step.genInfo("ARP output: %s" % arp_output)
        if "Received 0" in arp_output or "Received" not in arp_output:
            self.step.genWarning("ARP resolution failed for %s. This may indicate a DPDK ARP defect." % self.tb_para['ECVA-LAN0'])

        # Step 4: Verify ICMP reachability before iperf
        self.step.genStep("Verify ICMP reachability from TGA to ECVA LAN0 %s before iperf" % self.tb_para['ECVA-LAN0'])
        ping_output = self.tgs[0]['tgsess'].execute("ping %s -I eth1 -c 5 -W 3" % self.tb_para['ECVA-LAN0'])
        self.step.genInfo("Ping output: %s" % ping_output)
        import re
        match = re.search(r'(\d+)\s+packets?\s+transmitted,\s+(\d+)\s+received.*?(\d+)%\s+packet\s+loss', ping_output)
        if match:
            received = int(match.group(2))
            loss_pct = int(match.group(3))
            self.step.genInfo("Pre-iperf ping: received=%d, loss=%d%%" % (received, loss_pct))
            assert received > 0, \
                "ICMP reachability check FAILED. 0 packets received from %s. " \
                "Possible ARP failure on LAN side (DPDK defect)." % self.tb_para['ECVA-LAN0']
        else:
            self.step.genWarning("Could not parse ping output for pre-iperf reachability check")

        # Step 5: Reset all active flows
        self.step.genStep("Reset all active flows")
        self.spsessions[0].execute('active-flows reset-all')
        time.sleep(10)

        # Step 6-7: Start iperf server on TGA and client on ECVA
        self.ports = '2012'
        fName = "iperf_%s.out" % self.ports
        errName = "err_%s.out" % self.ports
        applianceCliToShell(self.spsessions[0])
        self.step.genStep("Send UDP traffic (port: %s) from ECVA LAN0: %s to TGA: %s." % (self.ports, self.tb_para['ECVA-LAN0'], self.tgs[0]['datapath_ip']))
        self.tgs[0]['tgsess'].execute("nohup iperf -s -p %s &" % self.ports)
        self.spsessions[0].execute("nohup iperf -c %s -p %s -u -B %s -t 90 > %s 2> %s &" % (self.tgs[0]['datapath_ip'], self.ports, self.tb_para['ECVA-LAN0'] ,fName, errName))

        # Step 8: Verify UDP flow exists in flow table
        tunnel_name = "pass-through"
        self.__verifyFlows('udp', tunnel_name)

        # Step 9: Switch ECVA back to CLI mode
        applianceShellToCli(self.spsessions[0])

    def __verifyFlows(self, protocol, tunnel):
        self.step.genStep("Verify one %s flow(src IP: %s, dst IP: %s) is sent through tunnel %s." % (protocol, self.tgs[0]['datapath_ip'],  self.tb_para['ECVA-LAN0'], tunnel))
        flows = applianceGetBySp(RestURL.FLOWS, self.sps[0])['flows']
        self.step.genInfo("Raw flows rest data: %s." % flows)
        flows = [x for x in flows if sorted([self.tgs[0]['datapath_ip'], self.tb_para['ECVA-LAN0']]) == sorted([x[9], x[16]]) and protocol == x[26] and tunnel in x[27]]
        self.step.genInfo("Filtered flows rest data: %s." % flows)
        num = len(flows)
        assert_equal(num, 1, "%s %s flow is found, the number of the flow should be 1." % (num, protocol))

    def tearDown(self):
        try:
            applianceCliToShell(self.spsessions[0])
            self.spsessions[0].execute("killall -9 iperf")
            applianceShellToCli(self.spsessions[0])
            self.tgs[0]['tgsess'].execute("killall -9 iperf")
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

