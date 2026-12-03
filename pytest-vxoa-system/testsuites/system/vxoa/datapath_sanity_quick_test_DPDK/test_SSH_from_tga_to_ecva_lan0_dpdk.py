import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import lab_credentials


pytestmark = [
    pytest.mark.sanity_quick_test_dpdk,
    pytest.mark.test_SSH_from_tga_to_ecva_lan0_dpdk
]
class test_SSH_from_tga_to_ecva_lan0_dpdk(FlowsHelpers,TestCase):
    """
    VXOA: SSH tga to ecva lan0 (TGA → ECVA)
    Validates end-to-end SSH connectivity from TGA to ECVA LAN0.
    Also verifies ARP resolution and ICMP reachability before SSH to catch LAN-side ARP failures (DPDK defect).
    author: Natasha

    STEPS:
    1. Setup appliance sessions, TG sessions and delete all existing tunnels
    2. Configure passthrough orchestration tunnels on both ECVA and ECVB
    3. Abort any existing SSH sessions on TGA
    4. Verify ARP resolution for ECVA-LAN0 from TGA
    5. Verify ICMP reachability (ping) from TGA to ECVA LAN0 before SSH
    6. Reset all active flows on ECVA
    7. SSH from TGA to ECVA LAN0 and verify login is successful
    8. Verify SSH session is established end-to-end (CLI prompt received)
    9. Exit SSH session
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

    def test_SSH_from_tga_to_ecva_lan0_dpdk(self):
        self.configOrchTunnels()
        abortSshLogin(self.tgs[0])

        # Step 4: Verify ARP resolution for ECVA-LAN0 from TGA
        self.step.genStep("Verify ARP resolution for %s from TGA" % self.tb_para['ECVA-LAN0'])
        arp_output = self.tgs[0]['tgsess'].execute("arping -c 3 -I eth1 %s" % self.tb_para['ECVA-LAN0'])
        self.step.genInfo("ARP output: %s" % arp_output)
        if "Received 0" in arp_output or "Received" not in arp_output:
            self.step.genWarning("ARP resolution failed for %s. This may indicate a DPDK ARP defect." % self.tb_para['ECVA-LAN0'])

        # Step 5: Verify ICMP reachability before SSH
        self.step.genStep("Verify ICMP reachability from TGA to ECVA LAN0 %s before SSH" % self.tb_para['ECVA-LAN0'])
        ping_output = self.tgs[0]['tgsess'].execute("ping %s -I eth1 -c 5 -W 3" % self.tb_para['ECVA-LAN0'])
        self.step.genInfo("Ping output: %s" % ping_output)
        import re
        match = re.search(r'(\d+)\s+packets?\s+transmitted,\s+(\d+)\s+received.*?(\d+)%\s+packet\s+loss', ping_output)
        if match:
            received = int(match.group(2))
            loss_pct = int(match.group(3))
            self.step.genInfo("Pre-SSH ping: received=%d, loss=%d%%" % (received, loss_pct))
            assert received > 0, \
                "ICMP reachability check FAILED. 0 packets received from %s. " \
                "Possible ARP failure on LAN side (DPDK defect)." % self.tb_para['ECVA-LAN0']
        else:
            self.step.genWarning("Could not parse ping output for pre-SSH reachability check")

        # Step 6: Reset all active flows
        self.step.genStep("Reset all active flows")
        self.spsessions[0].execute('active-flows reset-all')
        time.sleep(10)

        # Step 7-8: SSH from TGA to ECVA LAN0 and verify login
        self.step.genStep("SSH from TGA to ECVA LAN0 %s and verify login" % self.tb_para['ECVA-LAN0'])
        result,src_tg = self.sshLogin(src_tg=self.tgs[0]['tgsess'], dest_sp=self.tb_para['ECVA-LAN0'],
                                username='admin', password=lab_credentials.get('lab_password'))
        self.step.genInfo("Expect result is True, actual it is %s" % result)
        assert_true(result, "SSH login FAILED from TGA to ECVA LAN0 %s. "
                    "Possible ARP failure on LAN side (DPDK defect)." % self.tb_para['ECVA-LAN0'])

        # Step 9: Exit SSH session
        self.step.genStep("Exit SSH session")
        src_tg.execute('exit', timeout=10)

    def __verifyFlows(self, protocol, tunnel, spsession):
        self.step.genStep("Verify one %s flow(src IP: %s, dst IP: %s) is sent through tunnel %s." % (protocol, self.tgs[0]['datapath_ip'], self.tb_para['ECVA-LAN0'], tunnel))
        flows = applianceGetBySp(RestURL.FLOWS, spsession)['flows']
        self.step.genInfo("Raw flows rest data: %s." % flows)
        flows = [x for x in flows if sorted([self.tgs[0]['datapath_ip'], self.tb_para['ECVA-LAN0']]) == sorted([x[9], x[16]]) and protocol == x[26] and tunnel in x[27]]
        self.step.genInfo("Filtered flows rest data: %s." % flows)
        num = len(flows)
        assert_equal(num, 1, "%s %s flow is found, the number of the flow should be 1." % (num, protocol))

    def tearDown(self):
        try:
            abortSshLogin(self.tgs[0])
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

    def sshLogin(self, src_tg, dest_sp, username, password, timeout=20):
        etx = '\x03'  # <Ctrl+C>
        self.step.genInfo('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s@%s'
                          % (password, username, dest_sp))
        src_tg.execute('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s@%s'
                             % (password, username, dest_sp), timeout=timeout)
        time.sleep(5)
        ret = src_tg.execute('en')
        self.step.genInfo("CLI: %s" % ret)
        if '#' in ret:
            self.step.genInfo("Logged in, return True")
            #res = src_tg.execute('exit', timeout=10)
            return True,src_tg

        res = src_tg.execute(etx, timeout=10)  # <Ctrl+C> to make sure quit password prompt
        time.sleep(1)
        self.step.genInfo(res)
        return False