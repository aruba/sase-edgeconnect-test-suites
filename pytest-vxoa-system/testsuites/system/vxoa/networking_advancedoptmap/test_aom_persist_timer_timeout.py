import pytest
from api.common.apmgm_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.networking_advancedoptmap,
    pytest.mark.TestAOMPersistTimerTimeout
]
class TestAOMPersistTimerTimeout(TestCase):
    """
    Verify Optimization Advanced TCP features -- Persist timer Timeout.
    author: ekundel
    Testlink: vxoa-3067   
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # Get all appliance nodes info
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        tgs_info = createAllTgInfos()
        self.tgClient = tgs_info[0]
        self.tgServer = tgs_info[1]
        self.sp_name = ['spa', 'spb']

    def __configSubnetSharing(self, status='enable'):
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (status, self.sp_name[num]))
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets' on %s" % (status, self.sp_name[num]))
            configLocalSubnetsSharing(sess, status)

    def test_AOMPersistTimerTimeout(self):
        """
        Topology and operations on these nodes:
        tg_client   -   spa   -   wanem   -   spb   -   tg_server
        
        tg_client: Send tcp traffic to tg_server; Run tcpdump
        spa: Configure "Persist timer Timeout" 
        spb: Disable "Persist timer Timeout" 
        tg_server: Receiver tcp traffic from tg_client; Suspend tcpperf process
        """
        # enable subnet sharing
        self.__configSubnetSharing('enable')

        # Set opt map advanced option "Persist timer Timeout" to "30" on spa
        time_value = [30, 0]
        self.step.genStep('Open Optimization Policies page and clear previous entries.')
        self.step.genStep('Add a new rule and set "Persist timer Timeout" to "30" on spa.')
        for i,sess in enumerate(self.spsessions):
            deleteOptPolicies(sess)
            printCliError(sess.execute("opt-map map1 10 match protocol ip any any"))
            printCliError(sess.execute("opt-map map1 10 set advanced-tcp persist-drop %s" % time_value[i]))
        
        # Send tcp traffic with tcpperf
        self.step.genStep("Start traffic")
        port  =  self.drive_data["port"]
        tcpPerfOptimized = 0
        fName = 'test.out'
        sendTrafficsOnPortsByTcpPerf(self.tgServer, self.tgClient, port, bw=1000000, duration=120, endByte=1000000000000, optimized=tcpPerfOptimized)
        
        # On server TG, suspend tcpperf using command "killall -SIGSTOP tcpperf"
        self.step.genStep("Suspend tcpperf process on server.")
        self.step.genInfo(self.tgServer['tgsess'].execute('killall -SIGSTOP tcpperf'))
        time.sleep(2)
        
        # On client TG, run tcpdump
        ifIntfc = self.tgClient['datapath_if']
        ifIntIp = self.tgClient['datapath_ip']
        self.step.genStep("Run tcpdump -i {0} on client side TG {1}.".format(ifIntfc, ifIntIp))
        cliCmd = "nohup tcpdump -i {0} > {1} &".format(ifIntfc, fName)
        cliRet = self.tgClient['tgsess'].execute(cliCmd)
        time.sleep(2)
        
        # Wait a bit longer than the configured "Persist timer Timeout"
        # Stop the tcpdump process
        tDelay = 40
        self.step.genStep("waiting %s seconds" % tDelay)
        time.sleep(tDelay)
        self.tgClient['tgsess'].execute("killall -2 tcpdump")
        time.sleep(1)
        
        # Analyze tcpdump logs
        self.step.genStep("Get tcpdump results.")
        tcpDump = self.tgClient['tgsess'].execute("cat {0}".format(fName))
        self.tgClient['tgsess'].execute("rm -f {0}".format(fName))
        self.step.genInfo("Tcpdump logs: %s." % tcpDump)
        
        # Verify the reset flag is shown and the tcp window size is 0
        #22:23:15.815637 IP sel4-tga.46426 > 10.3.103.10.encrypted-llrp: Flags [P.], seq 1624062:1624240, ack 1, win 14600, length 178
        #22:23:15.817475 IP 10.3.103.10.encrypted-llrp > sel4-tga.46426: Flags [.], ack 1624240, win 0, length 0
        #22:23:16.019442 IP sel4-tga.46426 > 10.3.103.10.encrypted-llrp: Flags [.], ack 1, win 14600, length 0
        #22:23:16.019816 IP 10.3.103.10.encrypted-llrp > sel4-tga.46426: Flags [.], ack 1624240, win 0, length 0
        #22:23:16.424440 IP sel4-tga.46426 > 10.3.103.10.encrypted-llrp: Flags [.], ack 1, win 14600, length 0
        #22:23:16.424692 IP 10.3.103.10.encrypted-llrp > sel4-tga.46426: Flags [.], ack 1624240, win 0, length 0
        #22:23:17.234447 IP sel4-tga.46426 > 10.3.103.10.encrypted-llrp: Flags [.], ack 1, win 14600, length 0
        #22:23:17.234733 IP 10.3.103.10.encrypted-llrp > sel4-tga.46426: Flags [.], ack 1624240, win 0, length 0
        #22:23:18.854441 IP sel4-tga.46426 > 10.3.103.10.encrypted-llrp: Flags [.], ack 1, win 14600, length 0
        #22:23:18.854693 IP 10.3.103.10.encrypted-llrp > sel4-tga.46426: Flags [.], ack 1624240, win 0, length 0
        #22:23:22.098437 IP sel4-tga.46426 > 10.3.103.10.encrypted-llrp: Flags [.], ack 1, win 14600, length 0
        #22:23:22.098678 IP 10.3.103.10.encrypted-llrp > sel4-tga.46426: Flags [.], ack 1624240, win 0, length 0
        #22:23:28.578438 IP sel4-tga.46426 > 10.3.103.10.encrypted-llrp: Flags [.], ack 1, win 14600, length 0
        #22:23:28.578661 IP 10.3.103.10.encrypted-llrp > sel4-tga.46426: Flags [.], ack 1624240, win 0, length 0
        #22:23:40.770777 IP 10.3.103.10.encrypted-llrp > sel4-tga.46426: Flags [R.], seq 1, ack 1624240, win 0, length 0

        # tcpdump 3.9.8 output look like:
        # 00:10:53.976537 IP 10.8.211.20.50563 > 10.8.214.20.encrypted-llrp: P 1676248:1677080(832) ack 1 win 92
        # 00:10:53.985500 IP 10.8.214.20.encrypted-llrp > 10.8.211.20.50563: . ack 1677080 win 0
        # 00:10:54.187516 IP 10.8.211.20.50563 > 10.8.214.20.encrypted-llrp: . ack 1 win 92
        # 00:10:54.188143 IP 10.8.214.20.encrypted-llrp > 10.8.211.20.50563: . ack 1677080 win 0
        # 00:10:54.591509 IP 10.8.211.20.50563 > 10.8.214.20.encrypted-llrp: . ack 1 win 92
        # 00:10:54.592151 IP 10.8.214.20.encrypted-llrp > 10.8.211.20.50563: . ack 1677080 win 0
        # 00:10:55.399530 IP 10.8.211.20.50563 > 10.8.214.20.encrypted-llrp: . ack 1 win 92
        # 00:10:55.400135 IP 10.8.214.20.encrypted-llrp > 10.8.211.20.50563: . ack 1677080 win 0
        # 00:10:57.015521 IP 10.8.211.20.50563 > 10.8.214.20.encrypted-llrp: . ack 1 win 92
        # 00:10:57.016110 IP 10.8.214.20.encrypted-llrp > 10.8.211.20.50563: . ack 1677080 win 0
        # 00:10:57.668547 CDPv2, ttl: 180s, Device-ID 'OFFSHORE2-VXA'[|cdp]
        # 00:11:00.247532 IP 10.8.211.20.50563 > 10.8.214.20.encrypted-llrp: . ack 1 win 92
        # 00:11:00.247919 IP 10.8.214.20.encrypted-llrp > 10.8.211.20.50563: . ack 1677080 win 0
        # 00:11:06.711509 IP 10.8.211.20.50563 > 10.8.214.20.encrypted-llrp: . ack 1 win 92
        # 00:11:06.712191 IP 10.8.214.20.encrypted-llrp > 10.8.211.20.50563: . ack 1677080 win 0
        # 00:11:11.719076 arp who-has <redacted-ip> tell <redacted-ip>
        # 00:11:11.719100 arp reply <redacted-ip> is-at 00:50:56:9b:58:79 (oui Unknown)
        # 00:11:15.730040 IP 10.8.214.20.encrypted-llrp > 10.8.211.20.50563: R 1:1(0) ack 1677080 win 0

        self.step.genStep('Verify the flow is reset and window is 0.')
        #exp_line = filter(lambda x: re.search(":\s+.*(\[)?R(\.\],)?", x), tcpDump.split('\r\n'))[0]
        exp_line = [x for x in tcpDump.splitlines() if re.search("(:\s+.*?R(\s)(\1:1)?)|(:\s+.*\[?R\.\],?)", x)][0]
        assert_true("win 0" in exp_line)

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            abortSendTrafficsByTcpPerf(self.tgServer, self.tgClient)
            clearAllTgInfos([self.tgServer, self.tgClient])
            for num, sess in enumerate(self.spsessions):
                self.step.genStep("disable 'Automatically include local subnets' on %s" % self.sp_name[num])
                configLocalSubnetsSharing(sess, status='disable')
            for i,sess in enumerate(self.spsessions):
                deleteOptPolicies(sess)
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
