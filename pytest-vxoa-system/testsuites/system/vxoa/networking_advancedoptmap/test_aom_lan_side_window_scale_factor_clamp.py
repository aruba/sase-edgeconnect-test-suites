import pytest
from api.common.apmgm_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.networking_advancedoptmap,
    pytest.mark.TestAOMLanWinScaleClamp,
    pytest.mark.skip()
]
class TestAOMLanWinScaleClamp(TestCase):
    """
    Verify advanced TCP Accel options.
    To override the WSF on the SYN packet with a smaller value.
    Used if LAN has unusually large window but also lot of loss/OOO packets.
    author: ekundel
    Testlink: vxoa-3068
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        tgs_info = createAllTgInfos()
        self.tgServer = tgs_info[0]
        self.tgClient = tgs_info[1]
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sp_name = ['spa', 'spb']

    def __configSubnetSharing(self, status='enable'):
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (status, self.sp_name[num]))
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets' on %s" % (status, self.sp_name[num]))
            configLocalSubnetsSharing(sess, status)

    def __tcpWindowScaleSettings(self, default):
        """
        Change TCP Window Size.
        default: True/False; True - restore to default size; False - enlarge the size.
        """
        self.step.genStep("Change TCP Window Size settings by running the commands.")
        files = ['/proc/sys/net/ipv4/tcp_window_scaling', '/proc/sys/net/core/wmem_max', '/proc/sys/net/core/rmem_max',
                 '/proc/sys/net/ipv4/tcp_rmem', '/proc/sys/net/ipv4/tcp_wmem']
        if default:
            # Restore to default values
            # echo "1" > /proc/sys/net/ipv4/tcp_window_scaling
            # echo "131071" > /proc/sys/net/core/wmem_max
            # echo "131071" > /proc/sys/net/core/rmem_max
            # echo "4096 87380 4022272" > /proc/sys/net/ipv4/tcp_rmem
            # echo "4096 16384 4022272" > /proc/sys/net/ipv4/tcp_wmem
            for i,f in enumerate(files):
                self.tgClient['tgsess'].execute("echo %s > %s" % (self.drive_data['def_tcpws'][i], f))
        else:
            # Enlarge TCP Window Size
            # echo "1" > /proc/sys/net/ipv4/tcp_window_scaling
            # echo "16777216" > /proc/sys/net/core/wmem_max
            # echo "16777216" > /proc/sys/net/core/rmem_max
            # echo "4096 87380 16777216" > /proc/sys/net/ipv4/tcp_rmem
            # echo "8192 873800 16777216" > /proc/sys/net/ipv4/tcp_wmem
            for i,f in enumerate(files):
                self.tgClient['tgsess'].execute("echo %s > %s" % (self.drive_data['tcpws'][i], f))
        # To reload the settings
        self.tgClient['tgsess'].execute("sysctl -p")
    
    def test_AOMLanWinScaleClamp(self):
        """
        Topology and operations on these nodes:
        tg_server   -   spa   -   wanem   -   spb   -   tg_client
        
        tg_server: Receive tcp traffic from tg_client; Run tcpdump
        spa: Configure advanced option "LAN Side Window Scale Factor Clamp"
        tg_client: Send tcp traffic to tg_server
        """
        # enable subnet sharing
        self.__configSubnetSharing('enable')

        # Generate a random "LAN Side Window Scale Factor Clamp" value ranged from 1 to 7
        lwsc = random.randint(1,7)
        self.step.genStep('Open Optimization Policies page and clear previous entries.')
        deleteOptPolicies(self.spsessions[0])
        # Set advanced option "LAN Side Window Scale Factor Clamp" with the random value lwsc
        self.step.genStep('Add a new rule in the map, set "LAN Side Window Scale Factor Clamp" with %s.' % lwsc)
        printCliError(self.spsessions[0].execute("opt-map map1 10 match protocol ip any any"))
        printCliError(self.spsessions[0].execute("opt-map map1 10 set advanced-tcp lanside-wsfclamp %s" % lwsc))
        
        # Enlarge TCP window size
        self.__tcpWindowScaleSettings(False)
        
        # Run tcpdump on server side TG
        self.step.genStep('Run tcpdump on server side TG.')
        fName = "test.out"
        ifIntfc = self.tgServer['datapath_if']
        self.step.genInfo("Run tcpdump -i {0} on {1}".format(ifIntfc, self.tgServer['datapath_ip']))
        # Capture packets containing the SYN flag
        # tcpdump -i eth1 'tcp[tcpflags] & tcp-syn != 0'
        cliCmd = "nohup tcpdump -i {0} 'tcp[tcpflags] & tcp-syn != 0' > {1} &".format(ifIntfc, fName)
        cliRet = self.tgServer['tgsess'].execute(cliCmd)
        
        # Send traffic with tcpperf
        self.step.genStep("Start traffic.")
        port = self.drive_data['port']
        bRate = 1000000
        fTime = 2
        bCount = 100000000000000000
        tcpPerfOptomized = 0
        tcpwindow = 16000000
        sendTrafficsOnPortsByTcpPerf(self.tgServer, self.tgClient, port, bRate, fTime, bCount, tcpPerfOptomized, tcpwindow)
        time.sleep(fTime)
        
        # Terminate tcpdump and analyze the logs
        # 16:30:27.053562 IP theDudes-tgb.35047 > 10.1.109.20.encrypted-llrp: Flags [S], seq 3458095147, win 14600, options [mss 1460,sackOK,TS val 2799229167 ecr 0,nop,wscale 8], length 0 
        # 16:30:27.059847 IP 10.1.109.20.encrypted-llrp > theDudes-tgb.35047: Flags [S.], seq 2962837602, ack 3458095148, win 16384, options [mss 1408,nop,nop,sackOK,nop,wscale 0], length 0
        self.step.genStep("Get tcpdump results.")
        self.tgServer['tgsess'].execute("killall -2 tcpdump")
        time.sleep(2)
        tcpDump = self.tgServer['tgsess'].execute("cat {0}".format(fName))
        self.step.genInfo(tcpDump)
        dumpList = tcpDump.split('\r\n')
        self.step.genInfo(dumpList)
        for line in dumpList:
            self.step.genInfo(line)
            pattern = "IP "+self.tgServer['name']
            if pattern in line:
                x = re.search("wscale (%d)",line)
                wscale = x.group()

        #expline = filter(lambda x: '> ' + self.tgServer['datapath_ip'] in x, dumpList)[0]
        #wscale = int(expline.split('wscale ')[1][0])
        #Verify the "wscale" value in tcpdump log is equal to the configured value lwsc
        assert_equal(wscale, lwsc)
    
    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            abortSendTrafficsByTcpPerf(self.tgServer, self.tgClient)
            self.__tcpWindowScaleSettings(True) # Restore TCP window size
            clearAllTgInfos([self.tgServer, self.tgClient])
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


