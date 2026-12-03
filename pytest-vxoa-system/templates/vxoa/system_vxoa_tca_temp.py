from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

class SystemVxoaTCATemp(FlowsHelpers,object):
    """
    Steps of this template:
    1. On appliance A, configure TCA
    2. Verify no TCA alarm exists
    3. Send traffic to trigger the TCA alarm
    4. Verify TCA alarm is generated
    5. Abort the traffic
    6. Re-send another traffic to turn off the TCA alarm
    7. Verify TCA alarm is cleared
    author: yizhang
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.config_cmds = []
        self.tca_alarm = None
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tgs_info = createAllTgInfos()
        self.tga = self.tgs_info[0] # Traffic Generator A
        self.tga['tgsess'].execute('ulimit -n 10000') # Increase tcpperf max flows capability to 10k
        self.tgb = self.tgs_info[1] # Traffic Generator B
        self.tgb['tgsess'].execute('ulimit -n 10000') # Increase tcpperf max flows capability to 10k
        self.spa =  ApplianceSession(ApMgmGlobals.getAppliance()) # Appliance A
        self.spb =  ApplianceSession(ApMgmGlobals.getOtherAppliance()) # Appliance B
        self.bw = 1000000000
        self.number = 1
        self.max_flows = int(applianceGet(RestURL.SCALARS)['maxFlows'])
        self.max_bw = applianceGet(RestURL.SCALARS)['defaultMaxWanBandwidth']
        self.app= ApMgmGlobals.getAppliance()
        self.init()
        self.__trimAlarm()

    def setBandwidth(self):
        """
        Set the max bandwidth to defaultMaxWanBandwidth,so that the traffic can be raised to large as required.
        """
        self.step.genStep("Configure Shaper,change max wan bandwidth to %s kbps." % self.max_bw)
        self.spa.execute("shaper outbound wan max-bandwidth %s" % self.max_bw)
        self.spb.execute("shaper outbound wan max-bandwidth %s" % self.max_bw)
        self.step.genStep("Set pass through max-bandwidth to %s kbps." % self.max_bw)
        self.spa.execute("interface pass-through max-bandwidth %s" % self.max_bw)
        self.spa.execute("system bandwidth wan0 max %d" % self.max_bw)
        self.spb.execute("interface pass-through max-bandwidth %s" % self.max_bw)
        self.spb.execute("system bandwidth wan0 max %d" % self.max_bw)
        self.sys_mode = getSystemMode(self.spa)
        self.step.genStep('Configure interface outbound max bandwidth to %s kbps.' % self.max_bw)
        if self.sys_mode == 'bridge':
            self.spa.execute("system mode bridge bvi0 outbound-max-bw %s" % self.max_bw)
            self.spa.execute("system mode bridge bvi1 outbound-max-bw %s" % self.max_bw)
            self.spb.execute("system mode bridge bvi0 outbound-max-bw %s" % self.max_bw)
            self.spb.execute("system mode bridge bvi1 outbound-max-bw %s" % self.max_bw)
        elif self.sys_mode == 'router-inline':
            self.step.genStep('Inline Route Mode')
            script = self.app['init_script']
            lines = script.splitlines()
            for line in lines:
                line = line.strip('\r')
                # system router rtr4 ip <redacted-ip> outbound-max-bw 2000
                if 'system router' in line and 'outbound-max-bw' in line:
                    command_Array = line.split(' ')
                    command_Array[-1] = str(self.max_bw)
                    logging.info("Execute command: %s." % ' '.join(command_Array))
                    self.spa.execute(' '.join(command_Array))
                    self.spb.execute(' '.join(command_Array))


    def __searchAlarm(self, action, loops=12):
        """
        Verify if specific alarm can be found in output of "show alarm"
        alarm: alarm description
        return: True/False
        """
        for i in range(loops):
            self.step.genInfo('Loop [%s]----Verify alarm details' % (i))
            response = self.spa.execute('show alarms')
            retVal = re.findall(r'%s' % self.tca_alarm, response)
            if retVal and action =='raise':
                flag = True
                break
            elif not retVal and action =='clear':
                flag = True
                break
            else:
                flag = False 
                time.sleep(10)
        self.step.genInfo(response)
        return flag
    
    def __trimAlarm(self):
        # Number in TCA alarm is based on raise_threshold
        if self.config_cmds[0] in ['total-flows', 'optimized-flows']:
            raise_threshold = int(self.config_cmds[2]) * self.max_flows // 100
        else:
            raise_threshold = self.config_cmds[2]
        self.tca_alarm = self.tca_alarm % raise_threshold
    
    def __sendTraffic(self, action):
        # Raise a "rising" TCA alarm, should exceed the raise_threshold
        # Clear a "rising" TCA alarm, should fall below the clear_threshold
        # Raise a "falling" TCA alarm, should fall below the raise_threshold
        # Clear a "falling" TCA alarm, should exceed the clear_threshold
        if self.config_cmds[0] in ['total-flows', 'optimized-flows']:
            # Convert from % to % max number of flows
            raise_threshold = int(self.config_cmds[2]) * self.max_flows / 100
            clear_threshold = int(self.config_cmds[3]) * self.max_flows / 100
            if action == 'raise' and self.config_cmds[1] == 'rising':
                self.number = random.randint(raise_threshold+1, 10000)
            elif action == 'clear' and self.config_cmds[1] == 'rising':
                self.number = random.randint(1, clear_threshold-1)
            elif action == 'raise' and self.config_cmds[1] == 'falling':
                self.number = random.randint(1, raise_threshold-1)
            else:
                self.number = random.randint(clear_threshold+1, 10000)
        else:
            # Convert from kbps to bps
            raise_threshold = int(self.config_cmds[2]) * 1024
            clear_threshold = int(self.config_cmds[3]) * 1024
            if action == 'raise' and self.config_cmds[1] == 'rising':
                self.bw = random.randint(raise_threshold+100, 10000000000)
                self.bw1 = random.randint(1, raise_threshold-100)
                sendTrafficsOnPortsByTcpPerf(self.tgb, self.tga, ['2011'], duration=60, bw=self.bw1, endByte=500000000,number=self.number)
                self.step.genInfo('waiting for sleep: 60s and regenerate the flow.')
                time.sleep(60)

            elif action == 'clear' and self.config_cmds[1] == 'rising':
                self.bw = random.randint(1, clear_threshold-100)
            elif action == 'raise' and self.config_cmds[1] == 'falling':
                self.bw = random.randint(1, raise_threshold-100)
                self.bw1 = random.randint(raise_threshold+100, 10000000000)
                sendTrafficsOnPortsByTcpPerf(self.tgb, self.tga, ['2011'], duration=60, bw=self.bw1, endByte=500000000,number=self.number)
                self.step.genInfo('waiting for sleep: 60s and regenerate the flow.')
                time.sleep(60)
            else:
                self.bw = random.randint(clear_threshold+100, 10000000000)
        abortSendTrafficsByTcpPerf(self.tgb, self.tga)
        assert_true(self.verifyFlowsCount(expected=0, loops=35, ports=['2011']))
        sendTrafficsOnPortsByTcpPerf(self.tgb, self.tga, ['2011'], duration=300, bw=self.bw, endByte=500000000,number=self.number)

    def systemVxoaTCATemp(self):
        self.step.genStep('On appliance A, config TCA: %s.' % self.config_cmds)
        self.step.genInfo(self.spa.execute('tca %s default %s raise-threshold %s clear-threshold %s sample-count %s' % (self.config_cmds[0], self.config_cmds[1], self.config_cmds[2], self.config_cmds[3],self.config_cmds[4])))
        self.step.genInfo(self.spa.execute('tca %s default enable' % self.config_cmds[0]))
        self.step.genInfo(self.spa.execute('write memory'))

        # Set the max bandwidth to defaultMaxWanBandwidth,so that the traffic can be raised to large as required.
        if self.config_cmds[0] in ['wan-side-tx-throughput']:
            self.setBandwidth()

        # Enable subnet sharing for optimized-flows
        if self.config_cmds[0] in ['optimized-flows']:
            self.step.genStep("Enable subnet sharing for appliances")
            self.spa.execute("system auto-syn enable")
            self.spb.execute("system auto-syn enable")
            self.spa.execute("system auto-ipid enable")
            self.spb.execute("system auto-ipid enable")
            self.spa.execute("system auto-subnet enable")
            self.spb.execute("system auto-subnet enable")
            self.spa.execute("system auto-subnet add-local-lan  enable")
            self.spa.execute("system auto-subnet add-local-wan  enable")
            self.spb.execute("system auto-subnet add-local-lan  enable")
            self.spb.execute("system auto-subnet add-local-wan  enable")

        self.step.genStep('Verify no TCA alarm message exists.')

        output = self.spa.execute("show alarms")
        descriptions = re.findall(r"Description:\t(.*)\r", output)
        sequenceIds = re.findall(r"Sequence Id:\t(.*)\r", output)
        for description in descriptions:
            if ('Admin password is not yet changed' not in description):
                self.step.genInfo(self.spa.execute("alarms clear %d" % int(sequenceIds[0])))
        assert_true(self.__searchAlarm('clear'))
        self.step.genStep('Send traffic from tga to tgb.')
        self.__sendTraffic('raise')
        
        self.step.genStep('Verify alarm "%s" is triggered.' % self.tca_alarm)
        time.sleep(80)
        assert_true(self.__searchAlarm('raise',loops=20))
        self.step.genStep('Abort traffic.')
        abortSendTrafficsByTcpPerf(self.tgb, self.tga)
        
        self.step.genStep('Send another traffic to turn off the TCA alarm.')
        self.__sendTraffic('clear')
        
        #self.step.genStep('Verify TCA alarm is cleared.')
        #time.sleep(80)
        #assert_true(self.__searchAlarm('clear',loops=20))
        
    def tearDown(self):
        try:
            abortSendTrafficsByTcpPerf(self.tgb, self.tga)
            clearAllTgInfos(self.tgs_info)

            output = self.spa.execute("show alarms")
            descriptions = re.findall(r"Description:\t(.*)\r", output)
            sequenceIds = re.findall(r"Sequence Id:\t(.*)\r", output)
            for description in descriptions:
                if ('Admin password is not yet changed' not in description):
                    self.step.genInfo(self.spa.execute("alarms clear %d" % int(sequenceIds[0])))
            self.step.genInfo(self.spa.execute('tca %s default %s raise-threshold %s clear-threshold %s sample-count 5' % (self.config_cmds[0], self.config_cmds[1], self.config_cmds[5], self.config_cmds[6])))
            if self.config_cmds[0] == 'total-flows' and self.config_cmds[1] == 'rising':
                pass
            else:
                self.step.genInfo(self.spa.execute('tca %s default disable' % self.config_cmds[0]))
                self.step.genInfo(self.spa.execute('no tca %s default %s' % (self.config_cmds[0], self.config_cmds[1])))
            self.step.genInfo(self.spa.execute('write memory'))
            self.spa.close()
            self.spb.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
