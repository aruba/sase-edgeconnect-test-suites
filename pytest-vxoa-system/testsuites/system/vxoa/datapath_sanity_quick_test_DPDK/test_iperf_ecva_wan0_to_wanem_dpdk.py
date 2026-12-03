import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.sanity_quick_test_dpdk,
    pytest.mark.test_iperf_ecva_wan0_to_wanem_dpdk
]
class test_iperf_ecva_wan0_to_wanem_dpdk(FlowsHelpers,TestCase):
    """
    VXOA: Verify iperf ecva wan0 to wanem
    Validates end-to-end UDP iperf connectivity from ECVA WAN0 to WANEM.
    Also verifies ARP resolution and ICMP reachability before iperf to catch ARP failures (DPDK defect).
    author: Natasha

    STEPS:
    1. Setup appliance sessions, WANEM session and delete all existing tunnels
    2. Configure passthrough orchestration tunnels on both ECVA and ECVB
    3. Switch ECVA CLI to shell mode
    4. Verify ARP resolution for ECVA-WAN0-NEXTHOP from ECVA WAN0
    5. Verify ICMP reachability (ping) from ECVA WAN0 to WANEM nexthop before iperf
    6. Reset all active flows on ECVA
    7. Start iperf server on WANEM (UDP, port 2012)
    8. Start iperf client on ECVA WAN0 (UDP, 90s)
    9. Verify iperf session completes without errors
    10. Switch ECVA back to CLI mode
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
        self.wanem = [createWanemCliSession()]
        self.skip_errors = False if os.getenv("SKIP_ERRORS") == 'FALSE' else True

    def test_iperf_ecva_wan0_to_wanem_dpdk(self):
        self.configOrchTunnels()

        # Step 3: Switch ECVA CLI to shell mode
        applianceCliToShell(self.spsessions[0])

        # Step 4: Verify ARP resolution for ECVA-WAN0-NEXTHOP
        self.step.genStep("Verify ARP resolution for %s from ECVA WAN0" % self.tb_para['ECVA-WAN0-NEXTHOP'])
        arp_output = self.spsessions[0].execute("arping -c 3 -I wan0 %s" % self.tb_para['ECVA-WAN0-NEXTHOP'])
        self.step.genInfo("ARP output: %s" % arp_output)
        if "Received 0" in arp_output or "Received" not in arp_output:
            self.step.genWarning("ARP resolution failed for %s. This may indicate a DPDK ARP defect." % self.tb_para['ECVA-WAN0-NEXTHOP'])

        # Step 5: Verify ICMP reachability before iperf
        self.step.genStep("Verify ICMP reachability from ECVA WAN0 to WANEM nexthop %s before iperf" % self.tb_para['ECVA-WAN0-NEXTHOP'])
        ping_output = self.spsessions[0].execute("ping %s -I wan0 -c 5 -W 3" % self.tb_para['ECVA-WAN0-NEXTHOP'])
        self.step.genInfo("Ping output: %s" % ping_output)
        import re
        match = re.search(r'(\d+)\s+packets?\s+transmitted,\s+(\d+)\s+received.*?(\d+)%\s+packet\s+loss', ping_output)
        if match:
            received = int(match.group(2))
            loss_pct = int(match.group(3))
            self.step.genInfo("Pre-iperf ping: received=%d, loss=%d%%" % (received, loss_pct))
            assert received > 0, \
                "ICMP reachability check FAILED. 0 packets received from %s. " \
                "Possible ARP failure on WAN side (DPDK defect)." % self.tb_para['ECVA-WAN0-NEXTHOP']
        else:
            self.step.genWarning("Could not parse ping output for pre-iperf reachability check")

        # Step 6: Reset all active flows
        self.step.genStep("Reset all active flows")
        applianceShellToCli(self.spsessions[0])
        self.spsessions[0].execute('active-flows reset-all')
        time.sleep(10)
        applianceCliToShell(self.spsessions[0])

        # Step 7-8: Start iperf server on WANEM and client on ECVA
        self.ports = '2012'
        fName = "iperf_%s.out" % self.ports
        errName = "err_%s.out" % self.ports
        self.step.genStep("Send UDP traffic (port: %s) from ECVA WAN0: %s to WANEM: %s." % (self.ports, self.tb_para['ECVA-WAN0'], self.tb_para['ECVA-WAN0-NEXTHOP']))
        self.wanem[0].execute("nohup iperf -s -p %s -u &" % (self.ports))
        self.spsessions[0].execute("nohup iperf -c %s -p %s -u -t 90 > %s 2> %s &" % (self.tb_para['ECVA-WAN0-NEXTHOP'],self.ports,fName, errName))

        # Step 9: Verify iperf session completes without errors
        assert_true(self.__verifyIperfSession(fName, errName))

        # Step 10: Switch ECVA back to CLI mode
        applianceShellToCli(self.spsessions[0])

    def __verifyFlows(self, protocol, tunnel):
        self.step.genStep("Verify one %s flow(src IP: %s, dst IP: %s) is sent through tunnel %s." % (protocol, self.tb_para['ECVA-WAN0-NEXTHOP'], self.tb_para['ECVA-WAN0'], tunnel))
        flows = applianceGetBySp(RestURL.FLOWS, self.sps[0])['flows']
        self.step.genInfo("Raw flows rest data: %s." % flows)
        flows = [x for x in flows if sorted([self.tb_para['ECVA-WAN0'], self.tb_para['ECVA-WAN0-NEXTHOP']]) == sorted([x[9], x[16]]) and protocol == x[26] and tunnel in x[27]]
        self.step.genInfo("Filtered flows rest data: %s." % flows)
        num = len(flows)
        assert_equal(num, 1, "%s %s flow is found, the number of the flow should be 1." % (num, protocol))

    def __verifyIperfSession(self, filename, errorname):
        self.step.genStep("Check the iperf session is error free")
        for i in range(20):
            response = self.spsessions[0].execute("ps aux | grep iperf")
            self.step.genInfo(response)
            if "iperf -c" not in response:
                self.spsessions[0].execute("cat %s" % filename)
                output = self.spsessions[0].execute("cat %s" % errorname)
                self.step.genInfo(output)
                assert_true("failed" not in output)
                assert_true("error" not in output)
                return True
            else:
                time.sleep(10)
        return False

    def tearDown(self):
        try:
            applianceCliToShell(self.spsessions[0])
            self.spsessions[0].execute("killall -9 iperf")
            applianceShellToCli(self.spsessions[0])
            self.wanem[0].execute("killall -9 iperf")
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

