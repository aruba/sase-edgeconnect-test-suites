import pytest
from api.common.apmgm_dependency import *
import lab_credentials

"""
From: Eric Kundel [<redacted-email>]
Sent: Friday, January 09, 2015 9:00
To: Zhang, Ying
Cc: Nagam, Joydeep; Wei, Rongchang; Jiang, Xinzhi
Subject: RE: Question about system test vxoa-3065

The Keep-Alive-Timer script is the only test that required a lanem.

I don't know of another means of simulating what the lanem does, for example shutting down the interface would cause signals to be sent that would alert the appliance the interface went down invalidating the test.

 

Maybe for the time being we should leave the lanem out of the test bed and leave "keep_alive_timer.py" out of the job?

The lanem adds complexity to the system you don't need interfering with your near term objective of writing x number of stable regression tests.

 

Eric
"""

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.networking_advancedoptmap,
    pytest.mark.TestAOMKeepAliveTimer,
    pytest.mark.skip()
]
class TestAOMKeepAliveTimer(TestCase):
    """
    Verify advanced TCP Accel options, Keep Alive Timer..
    author: ekundel
    Testlink: vxoa-3065
    """
    def setUp(self):

        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.testSp1Server = self.drive_data["testSp1Server"][0]
        self.retest = int(self.drive_data["retest"][0])
        self.lanemIP = self.drive_data["lanemIP"][0]
        self.hostSP1 = ApMgmGlobals.getAppliance()
        self.hostSP2 = ApMgmGlobals.getOtherAppliance()

        self.wes = createAllWeInfos()
        tgs_info = createAllTgInfos()
        self.tga = tgs_info[0]  # SP1=VX side
        self.tgb = tgs_info[1]  # SP2=NX side
        sp1_name = self.hostSP1["name"].upper() # VX
        sp2_name = self.hostSP2["name"].upper() # NX
        
        if int(self.testSp1Server): # SP1 is server/remote side, SP2 is client local
            self.localTun = "%s_to_%s" % (sp2_name, sp1_name)
            self.remoteTun = "%s_to_%s" % (sp1_name, sp2_name)
            self.localSP = self.hostSP2
            self.remoteSP = self.hostSP1
            self.tgServer = self.tga
            self.tgClient = self.tgb    
            self.localIp = self.tgb['app_ip'] # appliance IP is got from the TG
            self.remoteIp = self.tga['app_ip']
        else: 
            self.localTun = "%s_to_%s" % (sp1_name, sp2_name)
            self.remoteTun = "%s_to_%s" % (sp2_name, sp1_name)
            self.localSP = self.hostSP2
            self.remoteSP = self.hostSP1
            self.tgServer = self.tgb  # vx is server side
            self.tgClient = self.tga
            self.localIp = self.tga['app_ip']
            self.remoteIp = self.tgb['app_ip']
        #pdb.set_trace()

        # set wanem to 0% loss
        logger.info("set wanem and lanem to 0% loss")
        self.wanem = session.Wan_Emulator(self.wes)
        # fixme may want to search for the kwanem file to load
        self.wanem.execute("insmod kwanem.ko.1.2.6")
        y = self.wanem.execute("./cfgWanLoss.tcl {}".format('0'))
        
        # Setup lanem and set to 0% loss
        #sendRemoteCmd('root', <redacted>, self.lanemIP, 'mount -o vers=3 sponges1:/sqa/tools/x86_64/linux/redhat/fedora10/tools /tools')
        sendRemoteCmd('root', lab_credentials.get('root_password'), self.lanemIP, 'insmod kwanem.ko.1.2.6')
        sendRemoteCmd('root', lab_credentials.get('root_password'), self.lanemIP, './cfgWanLoss.tcl 0')
        time.sleep(1)

        
    def test_AOMKeepAliveTimer(self):

        mode = 'udp'
        port = self.drive_data["port"][0] 
        if not self.retest:
            self.step.genStep("Appliance SP1, remote, server setup")
            Login(self.remoteSP).login()
            # set tunnel parameters
            createTunnel(self.remoteTun, self.localIp, mode)
            createRoutePolicy(self.remoteTun)
            Logout().logout()  # self.hostNx

            self.step.genStep("Appliance SP2 Setup")
            Login(self.localSP).login()
            time.sleep(1)
            # set tunnel parameters
            createTunnel(self.localTun, self.remoteIp, mode)
            createRoutePolicy(self.localTun)
            # set keep alive timer parameters
            advancedOptmap(port)

        #logger.info("Traffic Tunnel: {0}".format(self.tunSp1Sp2))
        self.step.genStep("Keep Alive Timer test")
        self.KeepAliveTimer()


    def KeepAliveTimer(self):
        retest = int(self.drive_data["retest"][0])
        fTime =  self.drive_data["flowTime"][0]
        bRate =  self.drive_data["flowRate"][0]
        bCount = self.drive_data["byteCount"][0]
        tTime =  self.drive_data["testTime"][0]
        port  =  self.drive_data["port"] # even for 1 port must be a list
        tcpPerfOptomized = 0
        
        logger.info("create the tpepd_wan0 interface")
        sp_sess = ApplianceSession(self.localSP)
        cliCmd = "tunbug 96m1"
        cliRet = sp_sess.execute(cliCmd)
        cliCmd = "tunbug 967"
        cliRet = sp_sess.execute(cliCmd)

        # login to remote/client side appliance shell
        spHost =  int(self.testSp1Server)
        sps = createAppShInfos(spHost)
        sps_sess = session.Appliance_Shell(sps)
        time.sleep(2)

        # clear the nohup.out file
        fName = 'ekhup'
        sps_sess.execute("cat /dev/null > %s" % fName)
        time.sleep(2)
        
        # start traffic
        logger.info("start traffic")
        retVal = startTrafficTcpperf(self.tgServer, self.tgClient, port, fTime, bRate, bCount, tcpPerfOptomized)
        time.sleep(2)
        
        # set wanem to 100% loss
        logger.info("set wanem and lanem to 100% loss")
        y = self.wanem.execute("./cfgWanLoss.tcl {}".format('100'))

        # set the lanem to 100% loss
        sendRemoteCmd('root', lab_credentials.get('root_password'), self.lanemIP, './cfgWanLoss.tcl 100')
        
        # run tcpdump on client side SP _spsshell
        logger.info("run tcpdump -i tpepd_wan0")
        cliCmd = "nohup tcpdump -i tpepd_wan0 > %s &" % fName
        cliRet = sps_sess.execute(cliCmd)
        tDelay = 150
        logger.info("waiting %s seconds" % tDelay)
        time.sleep(tDelay)

        sps_sess.execute("killall -2 tcpdump")
        #pdb.set_trace()
        time.sleep(2)
        # get tcpdump results
        logger.info("get tcpdump results")
        tcpDump = sps_sess.execute("cat {0}".format(fName))
        sps_sess.close()

        outList = []
        # parse the tcpperf file
        dumpList = tcpDump.split('\r\n')
        for dl in dumpList:
            if ' IP ' in dl:
                outList.append(dl)

        logger.info("Captured Packets of interest: %s" % outList)
        x = parseTcpDump(outList)
        assert_true(x)
        

    def tearDown(self):
        try:
            # abort traffic
            abortSendTrafficsByTcpPerf(self.tgServer, self.tgClient)
            # set the wanem to 0% loss
            self.wanem.execute("./cfgWanLoss.tcl {}".format('0'))

            # set the lanem to 0% loss
            sendRemoteCmd('root', lab_credentials.get('root_password'), self.lanemIP, './cfgWanLoss.tcl 0')
            sendRemoteCmd('root', lab_credentials.get('root_password'), self.lanemIP, 'rmmod /kwanem')
            
            if not self.retest:
                Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            if not self.retest:
                Sel().quit()

       
def parseTcpDump(dList):
# Verify this:  Interval=10, probe count= 7, 1st timeout = 40 sec
# '16:53:14.810186 IP 10.1.100.20.cvspserver > 10.1.109.20.35356: . 3411547003:3411547004(1) ack 2849901230 win 0', 
# '16:53:24.623213 IP 10.1.100.20.cvspserver > 10.1.109.20.35356: . 0:1(1) ack 1 win 0', 
# '16:53:34.483532 IP 10.1.100.20.cvspserver > 10.1.109.20.35356: . 0:1(1) ack 1 win 0', 
# '16:53:44.301407 IP 10.1.100.20.cvspserver > 10.1.109.20.35356: . 0:1(1) ack 1 win 0', 
# '16:53:54.132086 IP 10.1.100.20.cvspserver > 10.1.109.20.35356: . 0:1(1) ack 1 win 0', 
# '16:54:03.941871 IP 10.1.100.20.cvspserver > 10.1.109.20.35356: . 0:1(1) ack 1 win 0', 
# '16:54:13.755616 IP 10.1.100.20.cvspserver > 10.1.109.20.35356: . 0:1(1) ack 1 win 0', 
# '16:54:23.567752 IP 10.1.100.20.cvspserver > 10.1.109.20.35356: . 0:1(1) ack 1 win 0', 
# '16:54:33.383435 IP 10.1.100.20.cvspserver > 10.1.109.20.35356: . 0:1(1) ack 1 win 0', 
# '16:54:43.192655 IP 10.1.100.20.cvspserver > 10.1.109.20.35356: R 1:1(0) ack 1 win 64240'
# '\d+\:\d+\:\d+\.\d+\s[IP]\s\d+\.\d+\.\d+\.\d+\.\w+\s[>]\s\d+\.\d+\.\d+\.\d+\.\d+\:\s\.\s\d\:\d[(]\d[)]
# '\d+\:\d+\:\d+\.\d+\s\IP\s\d+\.\d+\.\d+\.\d+\.\w+\s\>\s\d+\.\d+\.\d+\.\d+\.\d+\:\s\.\s\d\:\d\(\d\)\s\w+\s\d\s\w+\s\d' 
    logging.info("Parsing tcpDump list")
    retVal = 0
    acks = 0
    reset = 0
    #pdb.set_trace()
    # search for the first FIN then count acks and additional fins
    for dl in dList:
        if re.search(r'ack 1 win 0',dl):
            acks += 1
        if ': R ' in dl:
            reset += 1
    
    logging.info("Verify tcpdump results ack = {0}, Reset = {1}".format(acks, reset))
    if acks == 9 and reset == 1:
        retVal = 1
    else:
        logger.info("Test Failed: Acks = {0}, Reset = {1}".format(acks, reset))
    return retVal
        
 
def startTrafficTcpperf(tgServer, tgClient, ports, fTime, bRate, bCount, optimized):        
    retVal = 0
    # server_tg_infos, client_tg_infos, ports, protocol='tcp', bw='5M', duration=10        
    logging.info("Server: {0}, Client: {1}, Port: {2}, Rate: {3}, Duration: {4}, ByteCount: {5}".format(tgServer, tgClient, ports, bRate, fTime, bCount))
    sendTrafficsOnPortsByTcpPerf(tgServer, tgClient, ports, bRate, fTime, bCount, optimized)
    time.sleep(1)
    retVal = 1
    return retVal
        
def advancedOptmap(port):
        opt = Optimization()
        optel = dict(list(opt.ens.items())+list(opt.el.items()))
        # delete the stock opt maps
        opt.tb.delete()
        time.sleep(1)
        
        logger.info('Add a new rule in the map.')

        btn_add = opt.be.button(ui_name=optel['button add_rule'])
        btn_add.click()
        time.sleep(1)

        prio = '11'
        prot = 'tcp'
        ports = '0:{}'.format(port)
        opt.tb.set(value={optel['table hdr_prio']:prio})
        opt.tb.set(prio,{optel['table hdr_proto']:prot})
        opt.tb.set(prio,{optel['table hdr_port']:ports})
        
        logger.info('Open "tcp accel details" of new rule.')
        loc1 = opt.tb.select(row=prio)['loc']
        opt.be.icon(attr=optel['icon accel_detail'], section=loc1).click(6)

        # verify the dialog is displayed
        accel_dg = opt.be.icon(attr=optel['icon accel_dialog'])
        assert_true(accel_dg.is_displayed())
        
        logger.info('Change the dialog setting and press Ok.')
        kat_val = ['10', '8', '40'] # int, cnt, 1st

        #pdb.set_trace()
        keepintvl = opt.be.inputbox(ui_name=optel['inputbox tcp_keepintvl'], axes='following', ui_name_partial=True).set(kat_val[0])
        keepcnt = opt.be.inputbox(ui_name=optel['inputbox tcp_keepcnt'], axes='following', ui_name_partial=True).set(kat_val[1])
        keepidle = opt.be.inputbox(ui_name=optel['inputbox tcp_keepidle'], axes='following', ui_name_partial=True).set(kat_val[2]) 

        time.sleep(1)

        btn_ok = opt.be.button(ui_name=optel['button acl_ok'], section=accel_dg.loc)
        btn_ok.click()

        logger.info('Click apply and verify the message of applying successfully is showed.')
        opt.be.button(ui_name=optel['button apply']).click()
        opt.waitWaitingDialogInvisiable()
        assert_true(opt.be.text(ui_name=optel['text apply_success_msg']).is_displayed())
        
            
        
