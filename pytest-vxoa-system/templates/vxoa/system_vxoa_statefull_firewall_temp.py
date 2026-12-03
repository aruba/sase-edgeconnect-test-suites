from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_helpers import *
from testsuites.system.common.system_mega_tun_helpers import *
import pdb

class SystemVxoaStatefullFirewallTemp(FlowsHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. On appliance 0 Server side and App 1 Client side
    2. appliance 0: configure tunnels and statefull firewall on
    3. tcpperf traffic passes
    4. set tunnel down forcing new traffic PT
    3. tcpperf traffic fails
    author: ekundel
    """
    #Overload the 'init' method to initialize variable
    def init(self):
        self.spApplianceMode=None
        self.spServerWan=None
        self.spServerLan=None
        self.spClientWan=None
        self.spClientLan=None
        self.tgClient = None
        self.tgServer = None
        self.secMode=None
        self.appIndexs=[]

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.portList = self.drive_data['port']        
        self.sps = []
        self.init()
        for appId in self.appIndexs:
            self.sps.append(ApMgmGlobals().getApplianceByIndex(appId))
        logger.info("Appliance Indexs: %s" % self.appIndexs)
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.beyond830 = compareApplianceVersion(self.spsessions[0], '8.3.0')

        # Enable subnets
        for session in self.spsessions:
            session.execute("system auto-tunnel disable")
            session.execute('system auto-subnet enable')
            session.execute('system auto-subnet add-local enable')
            session.execute('system auto-subnet add-local-lan enable')
            session.execute('system auto-subnet add-local-wan enable')
        self.step.genInfo('Delete existing tunnels and enable option "Automatically establish tunnels".')
        deleteTunnel(self.spsessions)

        # find the TG associates with the appliance interface
        if 1:
            testbed = unittest_globals.UnitTestGlobals.getTestbed()
            tgs = testbed.TGs()
            tgs_name = []
            for tg in tgs:
                if self.tgClient in tg['name'] or self.tgServer in tg['name']:
                    tgs_name.append(tg['name'])
            self.tgs = createSpecificTgInfos(tgs_name, params_match_rule='common')
        else:
            self.tgs = createAllTgInfos()
        
        if self.spApplianceMode == 'crm':
            self.spServerLan = 'pbr%s' % self.spServerLan
        self.tgServ,tgServerIp = self.findTrafficGenId(0, self.spServerLan)
        self.tgClient,tgClientIp = self.findTrafficGenId(1, self.spClientLan)
        serverAppIp = self.findApplianceIps(0, self.spServerWan)
        #pdb.set_trace()
        clientAppIp = self.findApplianceIps(1, self.spClientWan)

        # Set subnets and route policies test will fail if subnets only
        # create tunnels and route policy for server side appliance
        self.step.genInfo('create tunnels and route policies')
        spTuns = setTunnelsToMultipleSpsByRest(self.sps, 0)
        for key,val in spTuns.items():
            if serverAppIp in val:
                self.tunnel = key  # use this later to down the tunnel
                ipSubnet = tgClientIp.rsplit('.',1)[0] + '.0/24'
                break
        pri = 10
        self.setRoutePolicy(0, pri, ipSubnet, self.tunnel)
            
        # create tunnels and route policy for client side appliance
        spTuns = setTunnelsToMultipleSpsByRest(self.sps, 1)
        for key,val in spTuns.items():
            if clientAppIp in val:
                tunnel = key
                ipSubnet = tgServerIp.rsplit('.',1)[0] + '.0/24'
                break
        pri = 10
        self.setRoutePolicy(1, pri, ipSubnet, tunnel)
            
        self.step.genStep('Initialize firewall to allow all')
        self.spNode = 0   # server side appliance
        secMode = 0
        if self.spApplianceMode == 'bridge':
            self.setBridgeWanFirewall(self.spNode, self.spServerWan, secMode)
        else:
            self.setRouterWanFirewall(self.spNode, self.spServerWan, secMode)
        time.sleep(5)
        fw = self.getFwMode(self.spNode, self.spServerWan)
        assert_equal(fw, 0)
        
    def systemVxoaStatefullFirewallTemp(self):
        self.step.genInfo("Testing Firewall Start.")            
        # verify flows pass
        self.step.genInfo('******* Generate a flow.')
        fStat1 = 'No'
        cnt = 0
        while fStat1 != 'Yes' and cnt < 4:
            cnt += 1
            logger.info("Verify System is working properly attempt: %s" % cnt)
            sendTrafficsOnPortsByTcpPerf(self.tgs[self.tgServ], self.tgs[self.tgClient], self.portList, bw=100000, duration=1200, endByte=100000000000, optimized=0)
            time.sleep(2)
            # Verify flow
            rFlows = applianceGetBySp(RestURL.FLOWS, self.sps[0])
            abortSendTrafficsByTcpPerf(self.tgs[self.tgServ], self.tgs[self.tgClient])
            fStat1,tunTx,tunRx = self.verifyFlows(self.sps[self.spNode], rFlows, self.portList[0])
            logger.info("Phase 1 Firewall Allow All")
            logger.info("Phase 1 Test Flows Optimized: %s" % fStat1)
        assert_equal(fStat1, 'Yes')
        assert_equal(tunTx, self.tunnel)
        assert_equal(tunRx, self.tunnel)

        # enable statefull FW
        self.step.genStep('******* Enable FW.')
        secMode = self.secMode
        if self.spApplianceMode == 'bridge':
            self.setBridgeWanFirewall(self.spNode, self.spServerWan, secMode)
        else:
            self.setRouterWanFirewall(self.spNode, self.spServerWan, secMode)
        time.sleep(5)   
        
        fw = self.getFwMode(self.spNode, self.spServerWan)
        assert_equal(fw, self.secMode)
        # verify flows pass
        self.step.genInfo('******* Generate a flow.')
        sendTrafficsOnPortsByTcpPerf(self.tgs[self.tgServ], self.tgs[self.tgClient], self.portList, bw=100000, duration=1200, endByte=100000000000, optimized=0)
        time.sleep(2)
        cFlows = applianceGetBySp(RestURL.FLOWS, self.sps[0])
        fStat2,tunTx,tunRx = self.verifyFlows(self.sps[0], cFlows, self.portList[0]) # self.tgClnt['datapath_ip'],
        abortSendTrafficsByTcpPerf(self.tgs[self.tgServ], self.tgs[self.tgClient])
        if self.secMode == 2:
            logger.info("Phase 2 Statefull Firewall Enabled")
        if self.secMode == 1:
            logger.info("Phase 2 Wan Hardening Enabled")
        logger.info("Phase 2 Test Flows Optimized : %s" % fStat2)
        assert_equal(fStat2, 'Yes')
        assert_equal(tunTx, self.tunnel)
        assert_equal(tunRx, self.tunnel)
        
        # take down the tunnel verify flows fail
        self.step.genStep('******* Disable the tunnel the flow is on.')
        self.spsessions[self.spNode].execute("interface tunnel %s admin down" % self.tunnel)
        time.sleep(5)                
        # verify flows fail
        sendTrafficsOnPortsByTcpPerf(self.tgs[self.tgServ], self.tgs[self.tgClient], self.portList, bw=100000, duration=1200, endByte=100000000000, optimized=0)
        time.sleep(2)
        cFlows = applianceGetBySp(RestURL.FLOWS, self.sps[0])
        fStat3,tunTx,tunRx = self.verifyFlows(self.sps[self.spNode], cFlows, self.portList[0])        
        abortSendTrafficsByTcpPerf(self.tgs[self.tgServ], self.tgs[self.tgClient])
        
        if self.secMode == 2 and self.spApplianceMode != 'crm' and self.spApplianceMode != 'crm2':
            logger.info("Phase 3 Tunnel down and Statefull Firewall Enabled")
            logger.info("Phase 3 Test No Flows Allowed: %s" % fStat3)
            assert_true('No' in fStat3)
            assert_true('none' in tunTx.lower())
            assert_true('none' in tunRx.lower())
        if self.secMode == 1 and self.spApplianceMode != 'crm' and self.spApplianceMode != 'crm2':
            logger.info("Phase 3 Tunnel down and Wan Hardening Enabled")
            logger.info("Phase 3 Test No Flows Allowed: %s" % fStat3)
            assert_true('No' in fStat3)
            assert_true('none' in tunTx.lower())
            assert_true('none' in tunRx.lower())
        
        # verify flow other direction passes
        self.step.genStep('******* Generate a flow other direction.')
        sendTrafficsOnPortsByTcpPerf(self.tgs[self.tgClient], self.tgs[self.tgServ], self.portList, bw=100000, duration=1200, endByte=100000000000, optimized=0)
        time.sleep(2)
        cFlows = applianceGetBySp(RestURL.FLOWS, self.sps[0])
        fStat4,tunTx,tunRx = self.verifyFlows(self.sps[0], cFlows, self.portList[0]) # self.tgClnt['datapath_ip'],
        abortSendTrafficsByTcpPerf(self.tgs[self.tgClient], self.tgs[self.tgServ])
        if self.secMode == 2:
            logger.info("Phase 4 Statefull Firewall Enabled outgoing flow")
            logger.info("Phase 4 Test Flows: %s" % tunTx)
            assert_true('No' in fStat4)
            assert_true('pass-through' in tunTx or 'Passthrough' in tunTx)
            #assert_true('pass-through' in tunRx) # sometimes this, wtf
            #assert_true('none' in tunRx.lower()) # sometimes this, wtf
        if self.secMode == 1: 
            logger.info("Phase 4 Wan Hardening Enabled outgoing flow")
            logger.info("Phase 4 Test Flows: %s" % tunTx)
            assert_true('No' in fStat4)
            assert_true('pass-through' in tunTx or 'Passthrough' in tunTx)
            assert_true('none' in tunRx.lower())
        
        
    def findTrafficGenId(self, sp, ifName):
        # pass in lan interface to determine the TG connected to SP(lan)
        pbr = 0  # classic routing mode uses pbr need extra effort to find TG
        foundTG = 0
        if 'pbr' in ifName:
            ifName = ifName.split('pbr')[1] # get back ifName less the pbr tag
            pbr = 1  
        ipData = ''
        cnt = 0
        while cnt < 5:
            ipData = self.findApplianceIps(sp, ifName)
            if '.' in ipData:
                break
            time.sleep(2)
            cnt += 1
            
        for i,tg in enumerate(self.tgs):
            tgIp = tg['datapath_ip']
            if pbr: # assume the 3rd octet is off by 1 digit
                if tgIp.rsplit('.',1)[0][0:-1] == ipData.rsplit('.',1)[0][0:-1]:
                    foundTG = 1
                    break
            else:            
                if tgIp.rsplit('.',1)[0] == ipData.rsplit('.',1)[0]:
                    foundTG = 1
                    break

        if not foundTG:
            tgIp = 'TG Not Found'        
        return i,tgIp
    
    def findApplianceIps(self, sp, ifName):
        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[sp])
        ipData = ''
        for key, vals in restData.items():
            if key == "modeIfs":
                for val in vals:
                    if val["ifName"] == ifName:  # 
                        ipData = val["applianceIPs"][0]["ip"]
                        break
            if ipData: break
        return ipData
        
        
    def setRoutePolicy(self, sp, pri, ipSubnet, tunnel, mode=1):
        if not mode:    
            self.spsessions[sp].execute("no route-map map1 %s" % pri)
        else:
            self.spsessions[sp].execute("route-map map1 %s match matchstr dst_ip:%s" % (pri,ipSubnet))
            self.spsessions[sp].execute("route-map map1 %s set tunnel %s if-down pass-through" % (pri,tunnel))
        
    def getFwMode(self, sp, iFace):
        # Enable statefull firewall
        self.deploy = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[sp])
        fwMode = 0    
        for mIf in self.deploy['modeIfs']:
            if mIf['ifName'] == iFace:
                if 'bvi' in iFace:
                    wan = 'wan%s' % iFace[-1]
                    fwMode = mIf['applianceIPs'][0]['brifs'][wan]['harden']
                else:
                    fwMode = mIf['applianceIPs'][0]['harden']
        return fwMode


    def setBridgeWanFirewall(self, sp, wanIf, secMode):
        # Integer 0-Open, 1-Hardened, 2-Stateful Firewall
        if 'bvi' in wanIf:
            wanIf = 'wan%s' % wanIf[-1]
        self.spsessions[sp].execute('interface %s security-mode %s' %(wanIf,secMode))        

    def setRouterWanFirewall(self, sp, wanIf, secMode):
        self.deploy = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[sp])
        fwMode = 0    
        for mIf in self.deploy['modeIfs']:
            if mIf['ifName'] == wanIf:
                devNum = mIf['devNum']
                ip = mIf['applianceIPs'][0]['ip']        
        self.spsessions[sp].execute('system router %s ip %s security-mode %s' % (devNum,ip,secMode))
    

    def verifyFlows(self, sp, rFlows, portNum):
        flowSuccess = flow = 0
        aStatus = 'No'
        tun1 = 'none'
        tun2 = 'none'
        for flow in rFlows['flows']:  # flow[27,28,29] are tunnel info  bonded_tunnel_6 and 
            if flow[17] == int(portNum) or flow[10] == int(portNum): # flow[3] == portApp:   # flow[9] == srcIp and 
                self.step.genInfo("Current Flow ID: %s, Port: %s, Src: %s, Dest: %s" % (flow[0], flow[17],flow[9],flow[16]))
                flowId = flow[0]
                tun1 = flow[27] # TX Tunnel
                tun2 = flow[28] # RX Tunnel
                tun3 = flow[29] # Configured Tx Action 
                self.step.genInfo("Current tunnels for ID: %s: %s, %s, %s" % (flow[0], flow[27],flow[28],flow[29]))
                # verify dedup
                rCmd = RestURL.FLOW_DETAILS2 % (flowId, 'no')
                raw_info = applianceGetBySp(rCmd, sp)
                if self.beyond830:
                    aConfig = raw_info[1]['Optimization']['Optimization'][2]['TCP Acceleration Configured']
                    aStatus = raw_info[1]['Optimization']['Optimization'][3]['TCP Acceleration Status']
                else:
                    aConfig = raw_info[0]['General']['Optimization'][2]['TCP Acceleration Configured']
                    aStatus = raw_info[0]['General']['Optimization'][3]['TCP Acceleration Status']
                flowSuccess = 1
                break
        if not flowSuccess:
            self.step.genInfo("Current Flow Info: {0}".format(flow))
            aStatus = 'No Matching Flow'
        return (aStatus,tun1,tun2)


    def tearDown(self):
        try:
            secMode = 0
            if self.spApplianceMode == 'bridge':
                self.setBridgeWanFirewall(self.spNode, self.spServerWan, secMode)
            else:
                self.setRouterWanFirewall(self.spNode, self.spServerWan, secMode)
            self.step.genStep('Restore settings.')
            clearAllTgInfos(self.tgs)
            deleteTunnel(self.spsessions)
            for i, sess in enumerate(self.spsessions):
                self.setRoutePolicy(i, 10, 0, '', mode=0)
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
