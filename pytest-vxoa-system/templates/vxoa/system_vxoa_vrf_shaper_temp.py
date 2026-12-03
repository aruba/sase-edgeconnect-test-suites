from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import UpgradeAppliance

class SystemVxoaVrfShaperTemp(SystemVxoaVRFTemp,FlowsHelpers):
    """
    Template for VRF shaper
    author: Natasha
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.tc = ['1', '2']
        self.min_bw_pc = []
        self.min_bw_abs = []
        self.max_bw_pc = []
        self.max_bw_abs = []
        self.ew_pc = []
        self.prio = []

    def setUp(self):
        self.vrf_init()
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_src_ip3 = self.drive_data['flow_src_ip'][2]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.step.genInfo("Completed Initial setup")

        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps_name = ['a', 'b']
        self.tgs_name = ['tga', 'tgb']
        self.ports = self.drive_data['port']
        self.deviation = float(self.drive_data['deviation'][0])
        self.deviation_for_all = float(self.drive_data['deviation'][1])
        self.protocol = 'udp'
        self.interface = 'wan'
        self.tc = ['1', '2']
        self.min_bw_pc = []
        self.min_bw_abs = []
        self.max_bw_pc = []
        self.max_bw_abs = []
        self.ew_pc = []
        self.prio = []
        self.max_bw = 20000
        self.interface_max_bw = None
        self.direction = 'outbound'
        self.gms_rest = GmsRest()
        self.realtime_inbound_filter = 'LTX_BYTES'
        self.exp_bw = []
        self.init()

        self.def_tc = applianceGetByIndex(RestURL.SHAPERS_DEFAULT, self.sps_name[0])['traffic-class']
        self.interface_max_bw = self.max_bw if self.interface_max_bw == None else self.interface_max_bw

        self.wesession = None
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createSpecificTgInfos(self.tgs_name, params_match_rule='full')

    def getExpBW(self):
        self.exp_bw = []

    def initParameters(self):
        if self.min_bw_pc == []:
            self.min_bw_pc = [None for x in range(len(self.tc))]
        if self.min_bw_abs == []:
            self.min_bw_abs = [None for x in range(len(self.tc))]
        if self.max_bw_pc == []:
            self.max_bw_pc = [None for x in range(len(self.tc))]
        if self.max_bw_abs == []:
            self.max_bw_abs = [None for x in range(len(self.tc))]
        if self.ew_pc == []:
            self.ew_pc = [None for x in range(len(self.tc))]
        if self.prio == []:
            self.prio = [None for x in range(len(self.tc))]

    def restoreShaper(self):
        self.step.genInfo("Restore default settings for total wan shaper.")
        if compareApplianceVersion(self.spsessions[0],'8.1.9'):
            def_shaper = {"wan": {"max_bw": self.max_bw, "dyn_bw_enable": 'false', "accuracy": 5000, "enable": 'true', "traffic-class": self.def_tc}}
        else:
            def_shaper = {"wan": {"max_bw": self.max_bw, "accuracy": 5000, "enable": 'true',"traffic-class": self.def_tc}}
        list(map(lambda x: appliancePostBySp(RestURL.SHAPERS, def_shaper, x), self.sps))
        list(map(lambda x: appliancePostBySp(RestURL.SHAPERS_INBOUND, {}, x), self.sps))
        def_max_bw = {"max_bw": self.max_bw}
        list(map(lambda x: appliancePostBySp(RestURL.SHAPERS_PASSTHROUGH, def_max_bw, x), self.sps))

        self.step.genStep("Configure interfaces %s bandwith with the max one." % self.direction)
        self.spsessions[0].execute("system router rtr2 ip %s %s-max-bw %s" % (self.tb_params['SP1_APPIP'], self.direction, self.interface_max_bw))
        self.spsessions[1].execute("system router rtr2 ip %s %s-max-bw %s" % (self.tb_params['SP2_APPIP'], self.direction, self.max_bw))

        self.step.genStep("Erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)
    
    def configTC(self, tc, intf, dir='outbound', prio=None, min_bw_pc=None, min_bw_abs=None, ew_pc=None, max_bw_pc=None, max_bw_abs=None):
        self.step.genStep("Sec tc %s Priority: %s, min bw percent: %s, min bw absolute: %s, excess weighting: %s, max bw percent: %s, max bw absolute: %s." % (tc, prio, min_bw_pc, min_bw_abs, ew_pc, max_bw_pc, max_bw_abs))
        cmd = "shaper %s %s traffic-class %s " % (dir, intf, tc)
        if prio != None: self.spsessions[0].execute(cmd + "priority %s" % prio)
        if min_bw_pc != None: self.spsessions[0].execute(cmd + "min-bandwidth %s" % min_bw_pc)
        if min_bw_abs != None: self.spsessions[0].execute(cmd + "min-bandwidth-abs %s" % min_bw_abs)
        if ew_pc != None: self.spsessions[0].execute(cmd + "excess-weight %s" % ew_pc)
        if max_bw_pc != None: self.spsessions[0].execute(cmd + "max-bandwidth %s" % max_bw_pc)
        if max_bw_abs != None: self.spsessions[0].execute(cmd + "max-bandwidth-abs %s" % max_bw_abs)

    def configShaper(self, intf):
        self.step.genStep("Configure Shaper %s." % intf)
        self.spsessions[0].execute("shaper %s wan enable" % (self.direction))
        self.spsessions[0].execute("shaper %s %s enable" % (self.direction, intf))
        for i in range(len(self.tc)):
            self.configTC(tc=self.tc[i],
                          intf=intf,
                          dir=self.direction,
                          prio=self.prio[i],
                          min_bw_pc=self.min_bw_pc[i],
                          min_bw_abs=self.min_bw_abs[i],
                          ew_pc=self.ew_pc[i],
                          max_bw_pc=self.max_bw_pc[i],
                          max_bw_abs=self.max_bw_abs[i])

        self.spsessions[0].execute("show shaper configured")

    def configQoS(self):
        self.step.genStep('Configure QoS Map.')
        self.step.genStep('Delete all entries.')
        deleteQoSPolicies(self.spsessions[0])
        for i in range(len(self.tc)):
            self.step.genStep('Add Rule, with protocol udp, destination port number %s, set to traffic class %s.' % (self.ports[i], self.tc[i]))
            self.spsessions[0].execute("qos-map map1 %s0 match matchstr protocol:%s,either_port:%s" % (i+1, self.protocol, self.ports[i]))
            self.spsessions[0].execute("qos-map map1 %s0 set traffic-class %s" % (i+1, self.tc[i]))

    def sendFlows(self):
        self.step.genStep('Generate %s %s %s traffic through ports %s.' % (len(self.ports), self.protocol, self.direction, self.ports))
        src_tg, dst_tg = (self.tgs[0], self.tgs[1]) if self.direction == 'outbound' else (self.tgs[1], self.tgs[0])
        if self.protocol == 'udp':
            sendTrafficsOnPortsByIperf(dst_tg, src_tg, self.ports, protocol='udp', bw='1000M')
        elif self.protocol == 'tcp':
            #sendTrafficsOnPortsByTcpPerf(dst_tg, src_tg, self.ports, bw=500000000)
            sendTrafficsOnPortsByIperf(dst_tg, src_tg, self.ports, bw=500000000)
        # Need to sleep more time than send traffic duration to make sure flow is done before we parse flow logs
        self.step.genStep('Wait for 15 seconds.')
        time.sleep(15)

    def getFlowsBw(self):
        self.step.genStep('Calculate the expected bandwidth for each flow.')
        if self.exp_bw == []:
            self.getExpBW()

        loop = 5
        tc_num = len(self.exp_bw)
        total_bw = [0 for x in range(tc_num)]
        self.step.genStep("Get actual bandwidth for each flow every 5 seconds, and calculate the average value.")
        for i in range(loop):
            bw = [appliancePostBySp(RestURL.REALTIME_STATS, {"type": "trafficClass", "name": str(int(x)-1), "filter": "3"}, self.sps[0]) for x in self.tc]
            other_bw = self.getOtherBw()
            if other_bw != None:
                bw += other_bw
            if self.direction == 'outbound':
                bw = [(int(x['WTX_BYTES'][0][1]) + (int(x['OHEAD_WTX_BYTES'][0][1]) if 'OHEAD_WTX_BYTES' in x else 0)) * 8 / 1024 for x in bw]
            else:
                bw = [int(x[self.realtime_inbound_filter][0][1]) * 8 / 1024 for x in bw]
            total_bw = [total_bw[x] + bw[x] for x in range(tc_num)]
            time.sleep(5)
            self.step.genInfo("Loop #%s - bw: %s." % (i + 1, bw))
        self.act_bw = [float(total_bw[x]) / loop for x in range(tc_num)]

    def verifyFlowsBw(self):
        self.step.genStep('Verify shaped bandwidths are correct.')
        for i in range(len(self.exp_bw)):
            if i > 4:
                self.deviation = self.deviation_for_all #0.05 for all flows bw
            self.step.genInfo('Bw%s - act kbps: %s, exp kbps: %s, deviation: %s.' % (i+1, self.act_bw[i], self.exp_bw[i], self.deviation))
            if self.exp_bw[i] == None:
                continue
            assert_true(abs(self.exp_bw[i] - self.act_bw[i]) <= float(self.max_bw) * self.deviation)

    def disableBoost(self, disable=True):
        self.step.genStep("%s boost license." % ("Disable" if disable else "Enable"))
        for sess in self.spsessions:
            sess.execute("system eclicense boost %s" % ("disable" if disable else "enable"))

    def createUnderlayTunnel(self):
        spa = self.sps[0]['name']
        spb = self.sps[1]['name']
        spa_dpip = self.tb_params['SP2_APPIP']
        spb_dpip = self.tb_params['SP1_APPIP']
        self.spsessions[0].execute(
            "interface tunnel %s_to_%s create %s %s 32 auto gre_sp" % (spa, spb, spa_dpip, spb_dpip))
        self.spsessions[0].execute("interface tunnel %s_to_%s admin up" % (spa, spb))
        self.spsessions[0].execute("interface tunnel %s_to_%s ipsec enable" % (spa, spb))
        self.spsessions[1].execute(
            "interface tunnel %s_to_%s create %s %s 32 auto gre_sp" % (spb, spa, spb_dpip, spa_dpip))
        self.spsessions[1].execute("interface tunnel %s_to_%s admin up" % (spb, spa))
        self.spsessions[1].execute("interface tunnel %s_to_%s ipsec enable" % (spb, spa))
        self.verifyTunnelsUpCount(self.spsessions, 1)

    def applyOverlay(self, bonding_policy, wan_ports={'primary':['1', '2'], 'backup': []}):
        bp = {'ha': '1', 'hq': '2', 'ht': '3', 'he': '4'}
        self.step.genStep("Add and apply overlay: bonding policy %s, wan ports: %s." % (bonding_policy, wan_ports))
        ol = {'name': "shaper_test",
              'bondingPolicy': bp[bonding_policy],
              'wanPorts': wan_ports,
              'match': {"overlayAcl":"{\"data\":{\"Overlay_shaper_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        ol_id = self.gms_rest.addOverlay(ol)
        self.gms_rest.addApplyOverlays(overlayid=ol_id)
        self.verifyTunnelsUpCount(self.spsessions, 6)

    def applyOverlayWithCrossConnect(self, bonding_policy, wan_ports={'primary':['2', '6'], 'backup': []}):
        bp = {'ha': '1', 'hq': '2', 'ht': '3', 'he': '4'}
        self.step.genStep("Add and apply overlay: bonding policy %s, wan ports: %s." % (bonding_policy, wan_ports))
        wan_ports.update({'multiCrossConnect':{'Group1':['2', '6']}})
        ol = {'name': "shaper_test",
              'bondingPolicy': bp[bonding_policy],
              'wanPorts': wan_ports,
              'match': {"overlayAcl":"{\"data\":{\"Overlay_shaper_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        ol_id = self.gms_rest.addOverlay(ol)
        self.gms_rest.addApplyOverlays(overlayid=ol_id)
        self.verifyTunnelsUpCount([self.spsessions[0]], 6)

    def restoreOverlay(self):
        self.step.genStep("Remove applied overlay and delete them.")
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()

    def createPasshthroughTunnel(self, mode):
        name = "pt_tunnel_%s" % mode
        local_ip = self.tb_params['SP1_APPIP']
        remote_ip = self.tb_params['SP2_APPIP']
        self.spsessions[0].execute("interface tunnel %s create %s %s 100 auto %s" % (name, local_ip, remote_ip, mode))
        self.spsessions[0].execute("interface tunnel %s admin up" % name)
        self.spsessions[1].execute("interface tunnel %s create %s %s 100 auto %s" % (name, remote_ip, local_ip, mode))
        self.spsessions[1].execute("interface tunnel %s admin up" % name)
        time.sleep(1)
        return name

    def createRoutePolicy(self):
        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute("route-map map1 10 match protocol ip any any")
        self.spsessions[0].execute("route-map map1 10 set tunnel %s" % self.tunnel_name)

    def addLatencyAndLoss(self):
        self.wesession = createWanemCliSession()
        self.step.genStep("Add latency 200ms and loss 0.5% to the first link.")
        cfgWanDelayLoss(self.wesession, '1000000 1000000 200 0.5', '1000000 1000000 0 0')

    def installImage(self, spsession, image_url, fresh_install=True):
        self.step.genInfo("Image %s will be installed, fresh install: %s." % (image_url, fresh_install))
        if fresh_install:
            version = re.findall(r'image-(.*)\.', image_url)[0]
            UpgradeAppliance.upgrade_func(spsession, version, image_url)
        else:
            spsession.execute("image upgrade %s" % image_url)
            self.step.genInfo("Wait for appliance to boot.")
            result = session.waitForAppliancesToReboot([spsession], unreachableTimeout=300, rebootTimeout=300)
            if not result: self.step.genInfo("Upgrade was failed for this reason: %s." % self.spssession.execute("show image status"))
        self.step.genInfo("Wait for 60 seconds.")
        time.sleep(60)

    def configureDeployment(self):
        self.step.genStep("Add sub interface to wan0.")
        self.spsessions[0].execute("system router rtr3 ip %s /24 nexthop %s vlan 0" % (self.tb_params['evcb-wan0-sub-ip'], self.tb_params['wanem1-eth2']))
        self.spsessions[0].execute("system router rtr3 ip %s label 6" % (self.tb_params['evcb-wan0-sub-ip']))
        self.spsessions[0].execute("system router rtr3 ip %s outbound-max-bw %s" % (self.tb_params['evcb-wan0-sub-ip'], self.max_bw))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr1", "no system router rtr2", "no system router rtr3", "no system router rtr4"] \
               + [x for x in self.sps[0]['init_script'].splitlines() if 'system rout' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def getOtherBw(self):
        pass

    def restore(self):
        pass

    def systemVxoaVrfShaperTemp(self):
        self.initParameters()
        self.restoreShaper()
        self.configShaper(self.interface)
        self.configQoS()
        self.sendFlows()
        self.getFlowsBw()
        self.verifyFlowsBw()


    def createBIO_vrf(self, BIOdetail=None,count=1):
        self.step.genStep("Creating overlays")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        bioID = []
        if BIOdetail is None:
            for i in range(1,count+1):
                overlay = "Overlay_Testol0"+"%s" % i
                BIOdetail = {'name': "Testol0"+"%s" % i,
                                  'wanPorts': {"primary": ['1', '2'], "backup": []},
                                  'boostTraffic': True,
                                  'overlayFallbackOption': '1',
                                  'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                                     "localBreakout": {"primary": ["2"], "backup": []}},
                                  'match': {
                                      "overlayAcl": "{\"data\":{\"%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % overlay}}

                ol_id = self.gmsrest.addOverlay(BIOdetail)
                bioID.append(ol_id)
                self.step.genInfo("Overlays created %s" % i)
                self.gmsrest.addApplyOverlays(overlayid=ol_id)
        else:
            for overlay in BIOdetail:
                ol_id = self.gmsrest.addOverlay(overlay)
                #self.step.genInfo("Overlays created %s" % i)
                self.gmsrest.addApplyOverlays(overlayid=ol_id)
                bioID.append(ol_id)
        # return bioID

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.restore()
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            self.restoreShaper()
            deleteQoSPolicies(self.spsessions[0])
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
            if self.wesession != None:
                rmWanemDelay(self.wesession)
                self.wesession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
