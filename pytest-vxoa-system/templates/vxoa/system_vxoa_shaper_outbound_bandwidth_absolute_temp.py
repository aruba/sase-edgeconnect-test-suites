from api.common.apmgm_dependency import *

class SystemVxoaShaperWithBandWidthAbsoluteTemp(object):
    """
    Steps of this template:
    1. On appliance A, configure TCA
    2. Verify no TCA alarm exists
    3. Send traffic to trigger the TCA alarm
    4. Verify TCA alarm is generated
    5. Abort the traffic
    6. Re-send another traffic to turn off the TCA alarm
    7. Verify TCA alarm is cleared
    author: lyang
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.beyond817 = compareApplianceVersion(self.spsession, '8.1.7')
        self.wanemsession = createWanemCliSession()
        self.tgs = createSpecificTgInfos(["tga", "tgb"])
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        if self.tb_para['testbed_type'] == "hardware":
            self.tgs = createSpecificTgInfos(["tga1", "tgb1"])
        self.orig_shaper = self.__getShaper()
        self.max_bw = 4000
        self.ports = self.drive_data['port'][:2]
        self.min_bw1_pc = None
        self.min_bw1_abs = None
        self.min_bw2_pc = None
        self.min_bw2_abs = None
        self.max_bw1_pc = None
        self.max_bw1_abs = None
        self.max_bw2_pc = None
        self.max_bw2_abs = None
        self.ew1_pc = None
        self.ew2_pc = None
        self.prio1 = None
        self.prio2 = None
        self.init()

    def getExpBW(self):
        # compare min bandwidth and max bandwidth,
        # If you set Min Bandwidth to a value greater than Max Bandwidth, then Max overrides Min.
        min_bandwidth1 = max(self.max_bw * self.min_bw1_pc / 100, self.min_bw1_abs)
        min_bandwidth2 = max(self.max_bw * self.min_bw2_pc / 100, self.min_bw2_abs)

        max_bandwidth1 = min(self.max_bw * self.max_bw1_pc / 100, self.max_bw1_abs)
        max_bandwidth2 = min(self.max_bw * self.max_bw2_pc / 100, self.max_bw2_abs)

        if min_bandwidth1 > max_bandwidth1:
            self.exp_bw1 = max_bandwidth1
        else:
            self.exp_bw1 = min_bandwidth1
        if min_bandwidth2 > max_bandwidth2:
            self.exp_bw2 = max_bandwidth2
        else:
            self.exp_bw2 = min_bandwidth2

        if (max_bandwidth1 + max_bandwidth2) < self.max_bw:
            self.max_bw = max_bandwidth1 + max_bandwidth2
        self.step.genInfo("Current shaper Max Bandwidth: %s." % self.max_bw)
        # left bandwidth
        left_bw = self.max_bw - self.exp_bw1 - self.exp_bw2
        self.step.genInfo("Expect min bandwidth 1: %s, Expect min bandwidth 2: %s." % (self.exp_bw1, self.exp_bw2))
        self.step.genInfo("Current left bandwidth: %s." % left_bw)
        if left_bw <= 0:
            pass
        elif(self.exp_bw1 + left_bw * self.ew1_pc / (self.ew1_pc + self.ew2_pc)) > min(self.max_bw * self.max_bw1_pc / 100, self.max_bw1_abs):
            self.exp_bw1 = min(self.max_bw * self.max_bw1_pc / 100, self.max_bw1_abs)
            self.exp_bw2 = self.max_bw - self.exp_bw1
        else:
            self.exp_bw1 = self.exp_bw1 + left_bw * self.ew1_pc / (self.ew1_pc + self.ew2_pc)
            self.exp_bw2 = self.max_bw - self.exp_bw1
        self.step.genInfo("Expect max bandwidth 1: %s, Expect max bandwidth 2: %s." % (self.exp_bw1,self.exp_bw2))

    def __parseFlowLogs(self, server_tg):
        """
        Get transfer rate from flow logs, parse mbps to kbps if needed:
        1 MBit/s = 1 Mbps = 1,000 Kbps = 1000 Kbit/s
        server_tg: server tg infos
        resturn: a list, transfer rate for each port
        """
        result = []
        logs = getTcpPerfStats(server_tg, self.ports)
        for i,port in enumerate(self.ports):
            act_kbps = re.findall(r'([0-9\.]+) [KM]bits/sec', logs[i])[0]
            bw_type = re.findall(r'[KM]bits/sec', logs[i])[0]
            self.step.genInfo("port: %s, act_kbps: %s %s" % (port, act_kbps, bw_type))
            if bw_type.strip() == 'Mbits/sec':
                act_kbps = float(act_kbps) * 1000
            #if float(act_kbps) < 100:
            #    act_kbps = float(act_kbps) * 1024
            result.append(float(act_kbps))
        return result
    
    def __getShaper(self):
        response = self.spsession.execute("show shaper configured")
        shaper = re.findall(r'^\s+[1-9].*', response, re.M)
        shaper = [x.split() for x in shaper]
        self.step.genInfo("Current shaper: %s." % shaper)
        return shaper
    
    def __configShaper(self, tc, prio, min_bw_pc, min_bw_abs,ew_pc, max_bw_pc, max_bw_abs):
        cmd = "shaper outbound wan traffic-class %s " % tc
        if prio: printCliError(self.spsession.execute(cmd + "priority %s" % prio))
        if min_bw_pc:
            printCliError(self.spsession.execute(cmd + "min-bandwidth %s" % min_bw_pc))
        else:
            printCliError(self.spsession.execute(cmd + "min-bandwidth 0"))
        if min_bw_abs:
            printCliError(self.spsession.execute(cmd + "min-bandwidth-abs %s" % min_bw_abs))
        else:
            printCliError(self.spsession.execute(cmd + "min-bandwidth-abs 0"))
        if ew_pc: printCliError(self.spsession.execute(cmd + "excess-weight %s" % ew_pc))
        if max_bw_pc:
            printCliError(self.spsession.execute(cmd + "max-bandwidth %s" % max_bw_pc))
        else:
            printCliError(self.spsession.execute(cmd + "max-bandwidth 0"))
        if max_bw_abs:
            printCliError(self.spsession.execute(cmd + "max-bandwidth-abs %s" % max_bw_abs))
        else:
            printCliError(self.spsession.execute(cmd + "max-bandwidth-abs 0"))
        self.__getShaper()

    def CalculateTrafficClass(self):
        m = 0
        total_element1 = 0
        total_element2 = 0
        while m < 5:
            k = appliancePost(RestURL.REALTIME_STATS, {"type": "trafficClass", "name": "0", "filter": "3"})
            k2 = appliancePost(RestURL.REALTIME_STATS, {"type": "trafficClass", "name": "1", "filter": "3"})
            k_element1 = (k['WTX_BYTES'][0][1] * 8) / 1024
            k_element2 = (k2['WTX_BYTES'][0][1] * 8) / 1024
            total_element1 =total_element1+ k_element1
            total_element2 =total_element2+ k_element2
            m = m + 1
            time.sleep(4)
        act_bws = []
        act_bws.insert(0,(total_element1/m))
        act_bws.insert(1,(total_element2/m))
        return act_bws

    
    def SystemVxoaShaperWithBandWidthAbsoluteTemp(self):
        # Only supports 8.1.7
        if self.beyond817 is False:
            return
        # Erase system network memory
        self.step.genStep("Erase system network memory.")
        self.spsession.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

        # Config Delay/Loss to be 0 on wanem, otherwise will FAIL to check expected bw.
        self.step.genStep("Restore loss to 0 on wanem.")
        cfgWanDelayLoss(self.wanemsession, "4000 4000 0 0", "4000 4000 0 0")
        self.step.genStep("Wait for 90 secs.")
        time.sleep(90)

        self.step.genStep("Configure Shaper.")
        self.step.genStep('Change max wan bandwidth to %s kbps.' % self.max_bw)
        printCliError(self.spsession.execute("shaper outbound wan max-bandwidth %s" % self.max_bw))
        self.step.genStep('Set TC1 with %s Priority, %s Min BW, %s Min BW Abs, %s Excess Weighting, %s Max BW, %s Max BW Abs.' % (self.prio1, self.min_bw1_pc,  self.min_bw1_abs, self.ew1_pc, self.max_bw1_pc, self.max_bw1_abs))
        self.__configShaper(self.orig_shaper[0][0], self.prio1, self.min_bw1_pc, self.min_bw1_abs, self.ew1_pc, self.max_bw1_pc, self.max_bw1_abs,)
        self.step.genStep('Set TC2 with %s Priority, %s Min BW, %s Min BW Abs, %s Excess Weighting, %s Max BW, %s Max BW Abs.' % (self.prio2, self.min_bw2_pc, self.min_bw2_abs, self.ew2_pc, self.max_bw2_pc, self.max_bw2_abs))
        self.__configShaper(self.orig_shaper[1][0], self.prio2, self.min_bw2_pc, self.min_bw2_abs, self.ew2_pc, self.max_bw2_pc, self.max_bw2_abs)
        
        self.step.genStep('Configure QoS Map.')
        self.step.genStep('Delete all entries.')
        deleteQoSPolicies(self.spsession)
        self.step.genStep('Add Rule, with protocol udp, destination port number %s, set to traffic class 1.' % self.ports[0])
        printCliError(self.spsession.execute("qos-map map1 10 match protocol udp any any any %s" % self.ports[0]))
        printCliError(self.spsession.execute("qos-map map1 10 set traffic-class %s" % self.orig_shaper[0][0]))
        self.step.genStep('Add another rule with protocol udp, different destination port number %s , set to traffic class 2.' % self.ports[1])
        printCliError(self.spsession.execute("qos-map map1 20 match protocol udp any any any %s" % self.ports[1]))
        printCliError(self.spsession.execute("qos-map map1 20 set traffic-class %s" % self.orig_shaper[1][0]))

        self.step.genStep('Send 2 udp traffic from TG1 to TG2 through ports %s.' % self.ports)
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.ports, protocol='udp', bw='100M', duration=3)
        # Need to sleep more time than send traffic duration to make sure flow is done before we parse flow logs
        self.step.genStep('Wait for 60 seconds.')
        time.sleep(60)

        # self.step.genStep('Parse flow logs.')
        # act_bws = self.__parseFlowLogs(self.tgs[1])
        # self.step.genInfo(act_bws)
        self.step.genStep("Calculate traffic class stats")
        act_bws=[]
        act_bws=self.CalculateTrafficClass()

        self.step.genStep('Wait for 140 seconds.')
        time.sleep(120)
        
        self.step.genStep('Calculate the expected bandwidth for each flow.')
        self.getExpBW()
        self.step.genInfo('Exp bw1: %s, exp bw2: %s.' % (self.exp_bw1, self.exp_bw2))
        
        self.step.genStep('Verify shaped bandwidths are correct.')
        self.step.genInfo('TC1 - act kbps: %s, exp kbps: %s.' % (act_bws[0], self.exp_bw1))
        if self.exp_bw1==0:
            assert_true(abs(act_bws[0]-self.exp_bw1)<=10)
        else:
            assert_true((act_bws[0] / self.exp_bw1) >= 0.85 or (act_bws[0] / self.exp_bw1) <= 1.15)

        self.step.genInfo('TC2 - act kbps: %s, exp kbps: %s.' % (act_bws[1], self.exp_bw2))
        if self.exp_bw2==0:
            assert_true(abs(act_bws[1]-self.exp_bw2)<=10)
        else:
            assert_true((act_bws[1] / self.exp_bw2) >= 0.85 or (act_bws[1] / self.exp_bw2) <= 1.15)

    def tearDown(self):
        try:
            if self.beyond817 is False:
                return
            self.step.genStep('Restore settings.')
            rmWanemDelay(self.wanemsession)
            closeWanemCliSession(self.wanemsession)
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            self.step.genInfo("Original shapers: %s." % self.orig_shaper)
            self.__configShaper(self.orig_shaper[0][0], self.orig_shaper[0][2], self.orig_shaper[0][3], self.orig_shaper[0][4], self.orig_shaper[0][9], self.orig_shaper[0][6], self.orig_shaper[0][7])
            self.__configShaper(self.orig_shaper[1][0], self.orig_shaper[1][2], self.orig_shaper[1][3], self.orig_shaper[1][4], self.orig_shaper[1][9], self.orig_shaper[1][6], self.orig_shaper[1][7])
            deleteQoSPolicies(self.spsession)
            self.spsession.execute("write memory")
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
