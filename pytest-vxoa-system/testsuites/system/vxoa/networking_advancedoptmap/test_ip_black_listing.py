import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import *
import time
import logging
import pdb
import lab_credentials

logger = logging.getLogger(__name__)
pytestmark = [
    pytest.mark.system_regressionNo,
    pytest.mark.systemtest_vxoa,
    pytest.mark.test_ip_black_list,
    pytest.mark.skip()
]
class TestIpBlackListing(TestCase):
    """
    Verify advanced TCP Accel options, IP Black Listing.
    Used if path latency is more than 5 seconds or End Application servers do not accept the Ecorg Proprietary TCP option
    author: ekundel
    Testlink: vxoa-3069
    """
    def setUp(self):

        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.testSp1Server = self.drive_data["testSp1Server"][0]
        self.retest = 0 # int(self.drive_data["retest"][0])
        self.lanemIP = (lab_credentials.get('ip_0524')) # self.drive_data["lanemIP"][0]
        self.hostSP1 = ApMgmGlobals.getAppliance()  # seems like it is returning the other appliance that it used to???
        self.hostSP2 = ApMgmGlobals.getOtherAppliance()

        self.wes = createAllWeInfos()
        tgs_info = createAllTgInfos()
        self.tga = tgs_info[0]  # SP1=VX side
        self.tgb = tgs_info[1]  # SP2=NX side
        sp1_name = self.hostSP1["name"].upper() # NX
        sp2_name = self.hostSP2["name"].upper() # VX
        
        #if int(self.testSp1Server): # SP1 is server/remote side, SP2 is client local
        self.localTun = "%s_to_%s" % (sp1_name, sp2_name)
        self.remoteTun = "%s_to_%s" % (sp2_name, sp1_name)
        self.localSP = self.hostSP1
        self.remoteSP = self.hostSP2
        self.tgServer = self.tga
        self.tgClient = self.tgb    
        self.localIp = self.tgb['app_ip'] # appliance IP is got from the TG
        self.remoteIp = self.tga['app_ip']

        #pdb.set_trace()
    
        logger.info("Open ssh session to appliance")
        self.sp_sess = ApplianceSession(self.localSP)

        logger.info("set wanem and lanem to 0% loss")
        # set wanem to 0% loss
        self.wanem = session.Wan_Emulator(self.wes)
        # fixme may want to search for the kwanem file to load
        self.wanem.execute("insmod kwanem.ko.1.2.6")
        self.wanem.execute("./cfgWanDelayLoss.tcl {0} {1}".format('0', '0'))
        
        # Setup lanem and set to 0% loss
        #sendRemoteCmd('root', <redacted>, self.lanemIP, 'mount -o vers=3 sponges1:/sqa/tools/x86_64/linux/redhat/fedora10/tools /tools')
        sendRemoteCmd('root', lab_credentials.get('root_password'), self.lanemIP, 'insmod kwanem.ko.1.2.6')
        sendRemoteCmd('root', lab_credentials.get('root_password'), self.lanemIP, './cfgWanDelayLoss.tcl 0 0')
        time.sleep(1)

        
    def test_ip_blacklist(self):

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
        self.step.genStep("IP Black List test")
        self.IpBlackListEnabled()


    def IpBlackListEnabled(self):
        retVal1 = 0
        retVal2 = 0
        # set wanem to 6000 msec delay
        # set lanem to 100% loss
        # start a flow
        # create a loop reducing lanem loss until traffic flows
        # verify BL enabled the flow continues as un-optimized and the IP-BLL is incremented
        port  =  self.drive_data["port"] # even for 1 port must be a list
        tcpPerfOptimized = 0
        if not self.retest:
            blEnabled = 1
            # set ip blacklist checkbox
            advancedOptmap(port, blEnabled)
        
        # set wanem to 6000 ms delay
        logger.info("set wanem and lanem")
        self.wanem.execute("./cfgWanDelayLoss.tcl {0} {1}".format('6000', '0'))
        sendRemoteCmd('root', lab_credentials.get('root_password'), self.lanemIP, './cfgWanDelayLoss.tcl 0 100')

        # start traffic
        logger.info("start traffic")
        #retVal = startTrafficTcpperf(self.tgServer, self.tgClient, port, fTime, bRate, bCount, tcpPerfOptimized)
        sendTrafficsOnPortsByTcpPerf(self.tgServer, self.tgClient, port, bw=1000000, duration=120, endByte=1000000000000, optimized=tcpPerfOptimized)
        time.sleep(2)
        initIpBl = self.tunbug90('Tcps_ibl_add              :')
        
        # reduce lanem loss until flow starts
        loss = 90
        cnt = 0
        while cnt < 10:
            # lower the lanem loss
            sendRemoteCmd('root', lab_credentials.get('root_password'), self.lanemIP, './cfgWanDelayLoss.tcl 0 {0}'.format(loss))
            time.sleep(5)
            flowStats = self.isTrafficFlowing()
            if int(flowStats[0]):
                break
            cnt += 1
            loss -= 5

        time.sleep(5)
        sendRemoteCmd('root', lab_credentials.get('root_password'), self.lanemIP, './cfgWanDelayLoss.tcl 0 0')
        self.wanem.execute("./cfgWanDelayLoss.tcl 0 0")
        time.sleep(5)

        logger.info("Flow Stats, Active {0}, Accelerated {1}".format(flowStats[0],flowStats[1]))
        flowStats = self.isTrafficFlowing()
        if not int(flowStats[1]):
            retVal1 = 1
        
        logger.info("Check IP Black List")
        ipBl = self.tunbug90('Tcps_ibl_add              :')
        if int(ipBl) == int(initIpBl)+1:
            retVal2 = 1
        pdb.set_trace()
        
        # start another flow and validate it is un-optimized
        #if retVal2:
            
        logger.info("Verify No Additional Flow")
        assert_true(retVal1)
        assert_true(retVal2)

    def isTrafficFlowing(self):
        # Active TCP Flow :                0
        # Accelerated TCP Flow :           0
        # Active Non-TCP Flow :            0

        cliCmd = 'show tunnel {0} stats flow'.format(self.localTun)
        cliRet = self.sp_sess.execute(cliCmd)

        # parse the tcpperf file
        dl = cliRet.split('\r\n')
        Active = dl[2][-1]
        Accell = dl[3][-1]
        outlist = [Active, Accell]
        return outlist
        
    def tunbug90(self, find):
        # ex find = 'Tcps_ibl_add              :'
        retVal = 0
        cliCmd = "tunbug 90"
        cliRet = self.sp_sess.execute(cliCmd)
        cliList = cliRet.split('\r\n')
        
        for line in cliList:
            if find in line:
                retVal = line.split(': ')[1]
        return retVal

    def tearDown(self):
        try:
            # abort traffic
            abortSendTrafficsByTcpPerf(self.tgServer, self.tgClient)
            # set the wanem to 0% loss
            self.wanem.execute("./cfgWanDelayLoss.tcl 0 0")

            # set the lanem to 0% loss
            sendRemoteCmd('root', lab_credentials.get('root_password'), self.lanemIP, './cfgWanDelayLoss.tcl 0 0')
            sendRemoteCmd('root', lab_credentials.get('root_password'), self.lanemIP, 'rmmod /kwanem')
            
            if not self.retest:
                Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            if not self.retest:
                Sel().quit()

        
 
def startTrafficTcpperf(tgServer, tgClient, ports, fTime, bRate, bCount, optimized):        
    retVal = 0
    # server_tg_infos, client_tg_infos, ports, protocol='tcp', bw='5M', duration=10        
    logging.info("Server: {0}, Client: {1}, Port: {2}, Rate: {3}, Duration: {4}, ByteCount: {5}".format(tgServer, tgClient, ports, bRate, fTime, bCount))
    sendTrafficsOnPortsByTcpPerf(tgServer, tgClient, ports, bRate, fTime, bCount, optimized)
    time.sleep(1)
    retVal = 1
    return retVal
        
# port is the server port, e2eFin is 1 enabled, 0 disabled
def advancedOptmap(port, blEnable):
        opt = Optimization()
        optel = dict(list(opt.ens.items())+list(opt.el.items()))
        # delete the stock opt maps
        opt.tb.delete()
        time.sleep(1)
        
        logger.info('Add a new rule in the map.')

        btn_add = opt.be.button(ui_name=optel['button add_rule'])
        btn_add.click()
        time.sleep(1)

        prio = '12'
        prot = 'tcp'
        ports = '{}:0'.format(port)  # source port
        opt.tb.set(value={optel['table hdr_prio']:prio})
        opt.tb.set(prio,{optel['table hdr_proto']:prot})
        opt.tb.set(prio,{optel['table hdr_port']:ports})
        #opt.tb.set(prio,{optel['table hdr_des_ipsub']:destIp})
        
        logger.info('Open "tcp accel details" of new rule.')
        loc1 = opt.tb.select(row=prio)['loc']
        opt.be.icon(attr=optel['icon accel_detail'], section=loc1).click(6)

        # verify the dialog is displayed
        accel_dg = opt.be.icon(attr=optel['icon accel_dialog'])
        assert_true(accel_dg.is_displayed())
        
        logger.info('Change the dialog setting and press Ok.')
        blResult = opt.be.checkbox(ui_name=optel['checkbox tcp_ibl']).set(True if blEnable else False)

        time.sleep(1)

        btn_ok = opt.be.button(ui_name=optel['button acl_ok'], section=accel_dg.loc)
        btn_ok.click()

        logger.info('Click apply and verify the message of applying successfully is showed.')
        opt.be.button(ui_name=optel['button apply']).click()
        opt.waitWaitingDialogInvisiable()
        assert_true(opt.be.text(ui_name=optel['text apply_success_msg']).is_displayed())
        
