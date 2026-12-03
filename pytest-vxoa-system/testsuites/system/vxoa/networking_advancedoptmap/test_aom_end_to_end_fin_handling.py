import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.networking_advancedoptmap,
    pytest.mark.TestAOMEndToEndFinHandling
]
class TestAOMEndToEndFinHandling(TestCase):
    """
    Verify advanced TCP Accel option "End to End Handling".
    author: ekundel
    Testlink: vxoa-3066
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs = createAllTgInfos()
        self.tg_client = self.tgs[0]
        self.tg_server = self.tgs[1]
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sp_name = ['spa', 'spb']
        self.wesession = createWanemCliSession() # Create Wanem session

    def __configSubnetSharing(self, status='enable'):
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (status, self.sp_name[num]))
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets' on %s" % (status, self.sp_name[num]))
            configLocalSubnetsSharing(sess, status)

    def __verifyE2EFin(self, flag):
        """
        Verify the number of FINs and ACKs is correct when advanced option "End to End FIN Handling" is enabled or disabled.
        flag: 1/0; 1 - enable "End to End FIN Handling"; 0 - disable "End to End FIN Handling".
        return: True/False; True - the result is correct; False - the result is incorrect.
        """
        """
        Topology and operations on these nodes:
        tg_client   -   spa   -   wanem   -   spb   -   tg_server
        
        tg_client: Send tcp traffic to tg_server; Run tcpdump
        spa: Enable/disable "End to End FIN Handling"
        wanem: Set 20ms delay
        tg_server: Receive tcp traffic from tg_client
        """
        # Enable/disable advanced option "End to End FIN Handling"
        self.step.genStep('Clear previous rules and add a new rule.')
        deleteOptPolicies(self.spsessions[0])
        printCliError(self.spsessions[0].execute("opt-map map1 10 match protocol ip any any"))
        
        self.step.genStep('%s advanced option "End to End FIN Handling".' % ("Enable" if flag else "Disable"))
        printCliError(self.spsessions[0].execute("opt-map map1 10 set advanced-tcp e2e-fin-handling %s" % ("enable" if flag else "disable")))
        time.sleep(5)
        
        # Run tcpdump on client side TG
        self.step.genStep('Run tcpdump on local side TG.')
        fName = 'testhup.out'
        self.tg_client['tgsess'].execute("cat /dev/null > %s" % fName)
        # Capture the packets sent/received via datapath interface
        ifIntfc = self.tg_client['datapath_if']
        cliCmd = "nohup tcpdump -i %s > %s &" % (ifIntfc, fName)
        self.step.genInfo("run %s" % cliCmd)
        self.tg_client['tgsess'].execute(cliCmd)
        
        # Send traffic with tcpperf
        self.step.genStep('Send traffic for 2 seconds and stop it.')
        sendTrafficsOnPortsByTcpPerf(self.tg_server, self.tg_client, self.drive_data['port'], bw=1000000, duration=1, endByte=1000000000000, optimized=0)
        time.sleep(2)
        abortSendTrafficsByTcpPerf(self.tg_server, self.tg_client)
        
        # Terminate tcpdump and analyze the logs
        self.step.genStep('Terminate tcpdump.')
        self.tg_client['tgsess'].execute("killall -2 tcpdump")
        time.sleep(2)
        
        self.step.genStep('Get tcpdump results.')
        tcpDump = self.tg_client['tgsess'].execute("cat %s" % fName)
        self.step.genInfo(tcpDump)
        self.tg_client['tgsess'].execute('rm -f %s' % fName)
        dumpList = tcpDump.split('\r\n')
        #print dumpList
        #tcpdump 4.1.1
        # Captured Packets of interest: Enabled 
        #'11:06:23.365560 IP ekundel-tgb.38101 > 10.1.109.20.cvspserver: Flags [.], ack 1, win 14600, length 0', 
        #'11:06:24.380892 IP ekundel-tgb.38101 > 10.1.109.20.cvspserver: Flags [F.], seq 1, ack 1, win 14600, length 0', 
        #'11:06:24.384565 IP 10.1.109.20.cvspserver > ekundel-tgb.38101: Flags [.], ack 1, win 16383, length 0', 
        #'11:06:24.386552 IP 10.1.109.20.cvspserver > ekundel-tgb.38101: Flags [.], ack 2, win 16383, length 0', 
        #'11:06:24.388572 IP 10.1.109.20.cvspserver > ekundel-tgb.38101: Flags [F.], seq 1, ack 2, win 16383, length 0', 
        #'11:06:24.388589 IP ekundel-tgb.38101 > 10.1.109.20.cvspserver: Flags [.], ack 2, win 14600, length 0']

        # Captured Packets of interest:  Disabled
        #'14:40:22.219052 IP ekundel-tgb.59432 > 10.1.109.20.cvspserver: Flags [.], ack 1, win 14600, length 0', 
        #'14:40:23.086026 IP 10.1.109.20.cvspserver > ekundel-tgb.59432: Flags [F.], seq 1, ack 1, win 16384, length 0', 
        #'14:40:23.086140 IP ekundel-tgb.59432 > 10.1.109.20.cvspserver: Flags [.], ack 2, win 14600, length 0', 
        #'14:40:23.232397 IP ekundel-tgb.59432 > 10.1.109.20.cvspserver: Flags [F.], seq 1, ack 2, win 14600, length 0', 
        #'14:40:23.637026 IP 10.1.109.20.cvspserver > ekundel-tgb.59432: Flags [.], ack 2, win 16383, length 0']

        #tcpdump 3.9.8
        """
        Captured Packets of interest: Enabled
        01:33:22.364522 IP 10.7.191.20.38711 > 10.7.195.20.encrypted-llrp: . ack 1 win 92
        01:33:23.381839 IP 10.7.191.20.38711 > 10.7.195.20.encrypted-llrp: F 1:1(0) ack 1 win 92
        01:33:23.390696 IP 10.7.195.20.encrypted-llrp > 10.7.191.20.38711: . ack 1 win 256
        01:33:23.424411 IP 10.7.195.20.encrypted-llrp > 10.7.191.20.38711: . ack 2 win 256
        01:33:23.428340 IP 10.7.195.20.encrypted-llrp > 10.7.191.20.38711: F 1:1(0) ack 2 win 256
        01:33:23.428372 IP 10.7.191.20.38711 > 10.7.195.20.encrypted-llrp: . ack 2 win 92

        Captured Packets of interest:  Disabled
        01:33:41.528658 IP 10.7.191.20.52875 > 10.7.195.20.encrypted-llrp: . ack 1 win 92
        01:33:42.546905 IP 10.7.191.20.52875 > 10.7.195.20.encrypted-llrp: F 1:1(0) ack 1 win 92
        01:33:42.547245 IP 10.7.195.20.encrypted-llrp > 10.7.191.20.52875: . ack 2 win 256
        01:33:42.593468 IP 10.7.195.20.encrypted-llrp > 10.7.191.20.52875: F 1:1(0) ack 2 win 256
        01:33:42.593514 IP 10.7.191.20.52875 > 10.7.195.20.encrypted-llrp: . ack 2 win 92
        """
        self.step.genStep('Analyse tcpdump results.')
        acks = 0
        fins = 0
        firstFin = 0
        # Search for the first FIN then count acks and additional fins
        # For different tcpdump versions, the output is different
        #
        for dl in dumpList:
            if '[F.], seq' in dl or 'F 1:1' in dl:
                fins += 1
                firstFin = 1
            if ('[.], ack' in dl or '. ack' in dl) and firstFin:
                acks += 1
        self.step.genInfo("FINs: %s, ACKs: %s." % (fins, acks))
        # Enabled - FINs: 2, ACKs: 3
        if flag and fins == 2 and acks == 3:
            return True
        # Disabled - FINs: 2, ACKs: 2
        elif not flag and fins == 2 and acks == 2:
            return True
        else:
            return False
        
    def test_AOMEndToEndFinHandling(self):

        # enable subnet sharing
        self.__configSubnetSharing('enable')

        self.step.genStep('Set wanem to 20ms delay.')
        cfgWanDelayLoss(self.wesession, "20000 20000 20 0", "20000 20000 0 0")
        
        # Enable "End to End FIN Handling" and verify the result is expected
        assert_true(self.__verifyE2EFin(1))
        
        # Disable "End to End FIN Handling" and verify the result is expected
        assert_true(self.__verifyE2EFin(0))
        
    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            clearAllTgInfos(self.tgs)
            cfgWanDelayLoss(self.wesession, "20000 20000 0 0", "20000 20000 0 0") # Restore wanem delay to 0
            rmWanemDelay(self.wesession) # Remove module kwanem and related files from wanem
            closeWanemCliSession(self.wesession)
            deleteOptPolicies(self.spsessions[0])
            for num, sess in enumerate(self.spsessions):
                self.step.genStep("disable 'Automatically include local subnets' on %s" % self.sp_name[num])
                configLocalSubnetsSharing(sess, status='disable')
            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
