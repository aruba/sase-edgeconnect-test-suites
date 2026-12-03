from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_helpers import *
from testsuites.system.common.system_mega_tun_helpers import *
import pdb

class SystemVxoaOverlayStatefullFirewallTemp(FlowsHelpers, unittest.TestCase):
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
        self.secMode=None
        self.appIndexs=[]

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.portList = self.drive_data['port']        
        self.init()
        self.sps = []
        for appId in self.appIndexs:
            self.sps.append(ApMgmGlobals().getApplianceByIndex(appId))
        logger.info("Appliance Indexs: %s" % self.appIndexs)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.beyond816 = compareApplianceVersion(self.spsessions[0], "8.1.6")
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond830 = compareApplianceVersion(self.spsessions[0], "8.3.0")
        
        # Enable subnets
        for session in self.spsessions:
            session.execute("system auto-tunnel disable")
            session.execute('system auto-subnet enable')
            session.execute('system auto-subnet add-local enable')
            session.execute('system auto-subnet add-local-lan enable')
            session.execute('system auto-subnet add-local-wan enable')
        self.step.genStep('Delete existing tunnels and enable option "Automatically establish tunnels".')

        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        
        # Get applaices nepk
        self.nepks = [] 
        for i, sps in enumerate(self.sps): # only save keys of testbed appliances
            for app in appliances: # gms reports all applainces
                if app['hostName'] in sps['name']:
                    self.nepks.append(app['nePk'])
                    
        self.max_tun=3
        self.overlayTunnelBuilder()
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
        clientAppIp = self.findApplianceIps(1, self.spClientWan)

        #self.step.genStep("Wait for 30 secs.")
        #time.sleep(30)
        #self.step.genStep("Verify tunnels are applied by overlay.")
        self.step.genStep("Resync appliances.")
        self.resyncAppliances()
        
        # Set route policies test will fail if subnets only         
        self.step.genInfo('route policies')
        ipSubnet = None
        tIni,spTuns = self.getOverlayTunnelsRest(0)
        for key,val in spTuns.items():
            if serverAppIp in val:
                self.tunnel = key  # use this later to down the tunnel
                self.alias = val[2]
                ipSubnet = tgClientIp.rsplit('.',1)[0] + '.0/24'
                break
        pri = 10
        self.setRoutePolicy(0, pri, ipSubnet, self.tunnel)
        
        # create tunnels and route policy for client side appliance
        tIni,spTuns = self.getOverlayTunnelsRest(1)
            
        for key,val in spTuns.items():
            if clientAppIp in val:
                tunnel = key
                ipSubnet = tgServerIp.rsplit('.',1)[0] + '.0/24'
                break
        pri = 10
        self.setRoutePolicy(1, pri, ipSubnet, tunnel)
        self.step.genInfo('Initialize firewall to allow all')
        self.spNode = 0   # server side appliance
        secMode = 0
        if self.spApplianceMode == 'bridge':
            self.setBridgeWanFirewall(self.spNode, self.spServerWan, secMode)
        else:
            self.setRouterWanFirewall(self.spNode, self.spServerWan, secMode)
        time.sleep(5)
        fw = self.getFwMode(self.spNode, self.spServerWan)
        assert_equal(fw, 0)


    def systemVxoaOverlayStatefullFirewallTemp(self):
        self.step.genStep("Testing Statefull Firewall Start.")            
        # verify flows pass with no FW
        self.step.genInfo('******* Generate a flow.')
        logger.info("Verify System is working properly")
        sendTrafficsOnPortsByTcpPerf(self.tgs[self.tgServ], self.tgs[self.tgClient], self.portList, bw=100000, duration=1200, endByte=100000000000, optimized=0)
        time.sleep(2)
        # Verify flow
        rFlows = applianceGetBySp(RestURL.FLOWS, self.sps[0])
        fStat1,tunTx,tunRx = self.verifyFlows(self.sps[self.spNode], rFlows, self.portList[0])
        abortSendTrafficsByTcpPerf(self.tgs[self.tgServ], self.tgs[self.tgClient])
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))
        logger.info("Phase 1 Firewall Allow All")
        logger.info("Phase 1 Test Flows Optimized: %s" % fStat1)
        assert_equal(fStat1, 'Yes')
        if self.beyond816:
            assert_equal(tunTx, self.alias)
            assert_equal(tunRx, self.alias)
        else:
            assert_equal(tunTx, self.tunnel)
            assert_equal(tunRx, self.tunnel)

        # enable statefull FW
        self.step.genInfo('******* Enable Statefull FW.')
        secMode = self.secMode
        if self.spApplianceMode == 'bridge':
            self.setBridgeWanFirewall(self.spNode, self.spServerWan, self.secMode)
        else:
            self.setRouterWanFirewall(self.spNode, self.spServerWan, self.secMode)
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
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))
        if self.secMode == 2:
            logger.info("Phase 2 Statefull Firewall Enabled")
        if self.secMode == 1:
            logger.info("Phase 2 Wan Hardening Enabled")
        logger.info("Phase 2 Test Flows Optimized : %s" % fStat2)
        assert_equal(fStat2, 'Yes')
        if self.beyond816:
            assert_equal(tunTx, self.alias)
            assert_equal(tunRx, self.alias)
        else:
            assert_equal(tunTx, self.tunnel)
            assert_equal(tunRx, self.tunnel)

        # take down the tunnel verify flows fail
        self.step.genInfo('******* Disable the tunnel the flow is on.')
        self.spsessions[self.spNode].execute("interface tunnel %s admin down" % self.tunnel)
        time.sleep(5)                
        # verify flows fail
        sendTrafficsOnPortsByTcpPerf(self.tgs[self.tgServ], self.tgs[self.tgClient], self.portList, bw=100000, duration=1200, endByte=100000000000, optimized=0)
        time.sleep(2)
        cFlows = applianceGetBySp(RestURL.FLOWS, self.sps[0])
        fStat3,tunTx,tunRx = self.verifyFlows(self.sps[self.spNode], cFlows, self.portList[0])        
        abortSendTrafficsByTcpPerf(self.tgs[self.tgServ], self.tgs[self.tgClient])
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))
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
        self.step.genInfo('******* Generate a flow other direction.')
        sendTrafficsOnPortsByTcpPerf(self.tgs[self.tgClient], self.tgs[self.tgServ], self.portList, bw=100000, duration=1200, endByte=100000000000, optimized=0)
        time.sleep(2)
        cFlows = applianceGetBySp(RestURL.FLOWS, self.sps[0])
        fStat4,tunTx,tunRx = self.verifyFlows(self.sps[0], cFlows, self.portList[0]) # self.tgClnt['datapath_ip'],
        abortSendTrafficsByTcpPerf(self.tgs[self.tgClient], self.tgs[self.tgServ])
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))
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
            assert_true('pass-through' in tunTx)
            assert_true('none' in tunRx.lower())

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def overlayTunnelBuilder(self):
        self.exp_down_action = 'drop'
        self.lbp = 2
        down_action = {'pass-through': 1, 'pass-through-unshaped': 2, 'drop': 3}
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with Down Action set as '%s' and apply it to appliances." % (ol, self.exp_down_action))
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        self.restoreLabels()
        data = { "name": ol,"match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]},
                 "brownoutThresholds": {"loss": 10, "latency": 10, "jitter": 10},
                 "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]],wan_labels[self.drive_data['wan_labels'][1]]], "backup": []},
                 "bondingPolicy": self.lbp,"crossConnect": False, "useBackupOnBrownout": False, "trafficClass": "1",
                 "tunnelUsagePolicy": { "1": {"condition": 1,"links": ["1-1","2-2"]},
                 "2": {"condition": 2,"links": ["1-1","2-2"]}},
                 "boostTraffic": False, "overlayFallbackOption": down_action[self.exp_down_action]}
                 #"internetPolicy": {"policyList": [""],
                 #  "localBreakout": {"primary": [""],"backup": [""]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        logger.info("Apply overlays")
        #pdb.set_trace()
        for nepk in self.nepks:
            self.gmsrest.addApplyOverlays(nepk, self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, self.max_tun)
        #self.step.genStep("Enable option 'Automatically include local subnets'.")
        #map(lambda x: x.execute("system auto-subnet add-local enable"), self.spsessions)
        #self.step.genStep("Wait for 60 secs.")
        #time.sleep(60)

    def getOverlayTunnelsRest(self, spApp):
        tunData = {}
        ipList = []
        retVal = 0
        restData = applianceGetBySp(RestURL.TUNNELS, self.sps[spApp])
        tunnel_keys = sorted([x for x in list(restData.keys()) if 'tunnel_' in x])
        for key, value in restData.items():
            if tunnel_keys[0] in key:
                ipList.append(value["source"])
                ipList.append(value["destination"])
                ipList.append(value["alias"])
                tunData[key] = ipList
                ipList = []
                retVal += 1   
            if tunnel_keys[1] in key:
                ipList.append(value["source"])
                ipList.append(value["destination"])
                ipList.append(value["alias"])
                tunData[key] = ipList
                ipList = []
                retVal += 1   
           #print "key: %s, Value:%s" % (key,value)
        return retVal, tunData
        
        
    def findTrafficGenId(self, sp, ifName):
        # pass in lan interface to determine the TG connected to SP(lan)
        pbr = 0  # classic routing mode uses pbr need extra effort to find TG
        foundTG = 0
        if 'pbr' in ifName:
            ifName = ifName.split('pbr')[1] # get back ifName less the pbr tag
            pbr = 1  
        if 0:
            restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[sp])
            ipData = ''
            tgIp = ''
            for key, vals in restData.items():
                if key == "modeIfs":
                    for val in vals:
                        if val["ifName"] == ifName:  # 
                            ipData = val["applianceIPs"][0]["ip"]
                            break
                if ipData: break                
        else:           
            ipData = self.findApplianceIps(sp, ifName)
            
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
        ipData = 0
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
    

    def bridgeModeDeployment(self):
        {"sysConfig": {"mode": "","useMgmt0": false,"tenG": false,"bonding": false,"maxBW": 0,
         "propagateLinkDown": false,"singleBridge": false,"inline": false,"ifLabels": "object"},
         "modeIfs": [{"devNum": "","ifName": "","applianceIPs": [{"ip": "","mask": 0,"subif": "","vlan": "",
         "wanNexthop": "","label": "","lanSide": false,"wanSide": false,"dhcp": false,"harden": 0,
         "behindNAT": "", "maxBW": {"inbound": 0,"outbound": 0},
         "dhcpd": {"type": "","server": {"prefix": "","ipStart": "","ipEnd": "",
                   "gw": [""],"dns": [""],"ntpd": [""],"netbios": [""],"netbiosNodeType": "",
                   "maxLease": 0,"defaultLease": 0,"options": {"(dhcpOptionId)": ""},
         "host": {"(hostName)": {"mac": "","ip": ""}}},
         "relay": {"dhcpserver": [""],"option82": false,"option82_policy": ""}},
         "brifs": {"(ifname)": {"label": "","harden": 0,"wanSide": false,"lanSide": false}}}]}],
         "dpRoutes": [{"prefix": "", "nexthop": "", "intf": "", "metric": 0, "type": ""}]}    
    

    def verifyFlows(self, sp, rFlows, portNum):
        flowSuccess = flow = 0
        aStatus = 'No'
        tun1 = 'none'
        tun2 = 'none'
        tun3 = 'none'
        for flow in rFlows['flows']:  # flow[27,28,29] are tunnel info  bonded_tunnel_6 and 
            if flow[17] == int(portNum) or flow[10] == int(portNum) and not (flow[27] == 'Deleted' or flow[28] == 'Deleted' or flow[28] == 'Deleted'):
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

    def resyncAppliances(self):
        sp_ids = [x['id'] for x in getGmsRestSession(GmsRestURL.APPLIANCE)]
        postGmsRestSession(GmsRestURL.APPLIANCE_RESYNC, { "nePks": sp_ids})
        time.sleep(5)

    def tearDown(self):
        try:
            secMode = 0
            if self.spApplianceMode == 'bridge':
                self.setBridgeWanFirewall(self.spNode, self.spServerWan, secMode)
            else:
                self.setRouterWanFirewall(self.spNode, self.spServerWan, secMode)
            self.step.genStep('Restore settings.')
            clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()            
            #deleteTunnel(self.spsessions)
            for i, sess in enumerate(self.spsessions):
                self.setRoutePolicy(i, 10, 0, '', mode=0)
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
