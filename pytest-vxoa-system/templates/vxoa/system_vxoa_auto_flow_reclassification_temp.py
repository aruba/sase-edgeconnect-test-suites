import lab_credentials
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

class SystemVxoaAutoFlowReClassificationTemp(FlowsHelpers,unittest.TestCase):
    """
    Steps of this template:
    1. Enable and set flow re-classify period on Orchestrator.
    2. Config Route/Opt/Qos Policy.
    3. Generate Traffic
    4. Check the Flow's original setting.
    5. Update the Route/Opt/Qos policy.
    6. Verify Auto Flows Reclassification works or doesn't work in flow re-classify period.
    author: yye
    """
    # Overload the 'init' method to initialize variable
    def init(self):
        pass

    # Overlay the 'before' method to do some pre-setup
    def before(self):
        pass

    # Overload the 'after' method to exeucte steps after testing
    def after(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        #priority,10,30,5
        self.priority1 = self.drive_data['priority'][0]
        self.priority2 = self.drive_data['priority'][2]
        self.beyond819 = compareApplianceVersion(self.spsessions[0], "8.1.9")
        self.beyond901 = compareApplianceVersion(self.spsessions[0], "9.0.1")
        if self.beyond901:
            self.priority3 = self.drive_data['priority'][5]
        elif self.beyond819:
            self.priority3 = self.drive_data['priority'][5]
        else:
            self.priority3 = self.drive_data['priority'][7]
        #protocol,tcp,udp,icmp
        self.protocol = self.drive_data['protocol'][0]
        #defaultPeriod,60
        self.periodValue = self.drive_data['defaultPeriod'][0]
        self.duration = int(self.periodValue)
        #destination,pass-through,pass-through-unshaped,drop,auto-optimize
        self.destination1 = self.drive_data['destination'][0]
        self.destination2 = self.drive_data['destination'][2]
        #tunnel,pass-through,pass-through-unshaped,Policy drop
        if compareApplianceVersion(self.spsessions[0],'8.2.1'):
            self.tunnel1 = self.drive_data['tunnel'][3]
            if self.tb_para['testbed_type'] == 'hardware':
                self.tunnel1 = self.drive_data['tunnel'][4]
        else:
            self.tunnel1 = self.drive_data['tunnel'][0]

        self.tunnel2 = self.drive_data['tunnel'][2]
        #policy,Route,Opt,QoS
        self.policy=self.drive_data['policy'][0]
        self.overlay_flag = 'no'
        self.init()
        if self.destination1 == 'auto-optimize' or self.destination2 == 'auto-optimize' or self.overlay_flag == 'yes':
            self.configSubnetSharing('enable')
        if self.protocol == 'icmp':
            self.step.genInfo("Disable 'IP Id auto optimization' for ICMP flow reclassification")
            self.spsessions[0].execute("system auto-ipid disable")
        #port, 2401
        if self.protocol == 'tcp':
            self.port = ['2153']
        elif self.protocol == 'icmp':
            self.port = ['0']
        else:
            self.port = ['5001']
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.ips = [self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']]

        if self.tb_para['testbed_type'] == "hardware":
            self.selfgenFlows = 4
        elif self.tb_para['testbed_type'] == "virtual":
            self.selfgenFlows = 2

    def configSubnetSharing(self, status='enable'):
        for i,sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)

    def configRoutePolicies(self, protocol,destination,priority):
        deleteRoutePolicies(self.spsessions[0])
        self.step.genInfo('Add a rule with protocol: %s, destination: %s, priority: %s' % (protocol,destination,priority))
        self.spsessions[0].execute("route-map map1 %s match protocol %s any any" % (priority,protocol))
        if destination == 'pass-through':
            self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % priority)
        elif destination == 'pass-through-unshaped':
            self.spsessions[0].execute("route-map map1 %s set pass-through unshaped" % priority)
        elif destination == 'drop':
            self.spsessions[0].execute("route-map map1 %s set drop" % priority)
        elif destination == 'auto-optimize':
            self.spsessions[0].execute("route-map map1 %s set auto-optimize if-down pass-through" % priority)

    def configOptPolicy(self):
        self.spsessions[0].execute("no opt-map map1 %s" % self.priority1)
        self.spsessions[0].execute("no opt-map map1 %s" % self.priority2)
        self.step.genStep("Add Opt policy on appliance SPA")
        self.spsessions[0].execute('opt-map map1 %s match matchstr any' % self.priority1)
        self.step.genStep('Set default opt rule')
        self.spsessions[0].execute('opt-map map1 %s set protocol-specific none network-memory balanced payload enable header enable tcp enable' % self.priority1)

    def configQoSPolicy(self):
        deleteQoSPolicies(self.spsessions[0])
        self.step.genStep("Add QoS policy on appliance SPA")
        self.spsessions[0].execute('qos-map map1 %s match matchstr any' % self.priority1)
        self.step.genStep('Set default QoS rule')
        self.spsessions[0].execute('qos-map map1 %s set traffic-class 1 lan-qos trust-lan wan-qos trust-lan' % self.priority1)

    def updateRoutePolicies(self):
        if self.destination2 == 'pass-through':
            self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % self.priority1)
        elif self.destination2 == 'pass-through-unshaped':
            self.spsessions[0].execute("route-map map1 %s set pass-through unshaped" % self.priority1)
        elif self.destination2 == 'drop':
            self.spsessions[0].execute("route-map map1 %s set drop" % self.priority1)

    def updateOptPolicy(self):
        self.spsessions[0].execute("opt-map map1 %s modify-priority %s" % (self.priority1,self.priority2))

    def updateQoSPolicy(self):
        self.spsessions[0].execute("qos-map map1 %s modify-priority %s" % (self.priority1, self.priority2))

    def sendTraffic(self):
        self.spsessions[0].execute("active-flows reset-all")
        if self.protocol == 'icmp':
            self.step.genInfo('Aborting Traffic:')
            pingAbort(self.tgs[0])
            if compareApplianceVersion(self.spsessions[0],(lab_credentials.get('ip_0412'))):
                assert_true(self.verifyFlowsCount(expected=0, loops=35, ports=self.port))
            elif compareApplianceVersion(self.spsessions[0],'8.1.9'):
                assert_true(self.verifyFlowsCount(expected=self.selfgenFlows, loops=35, ports=self.port))
            else:
                assert_true(self.verifyFlowsCount(expected=0, loops=35, ports=self.port))
            self.step.genStep('Generate ICMP Traffic:')
            pinging(self.tgs[0], self.tgs[1])
        else :
            self.step.genInfo('Aborting Traffic:')
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            assert_true(self.verifyFlowsCount(expected=0, loops=35, ports=self.port))
            self.step.genStep('Generate Traffic:')
            sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.port, protocol=self.protocol,
                                       duration=self.duration)
        time.sleep(10)
        self.step.genInfo('Verify Flow Count is 1:')
        self.flows = [x for x in self.getFlows([3, 9, 16, 27],'no', ports=self.port) if x[-1] != 'Deleted']

        if self.tb_para['testbed_type']=="hardware":
            if len(self.flows)==1 or len(self.flows)==5:
                k=len(self.flows)
            assert_true(self.verifyFlowsCount(expected=k, ports=self.port))
        elif self.tb_para['testbed_type'] == "virtual":
            if len(self.flows)==1 or len(self.flows)==3:
                k=len(self.flows)
            assert_true(self.verifyFlowsCount(expected=k, ports=self.port))

    def configFlowReclassificationPeriod(self, periodValue, flag=True):
        self.step.genInfo('Get the OverlaysManagerSettings data')
        curData = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        autoReclassifySettings = {'enable': flag, 'autoReclassifyValues': periodValue}
        self.step.genStep('Set Enable to %s and flow re-classify period to %s on Orchestrator:' % (flag,periodValue))
        for key, d in list(autoReclassifySettings.items()):
            curData[key] = d
        self.step.genInfo(postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, curData))
        time.sleep(1)
        for i in range(10):
            self.step.genInfo('Loop [%s]----Check autoReclassifyValues: %s take effect on SPA' % ((i),periodValue))
            response = self.spsessions[0].execute('show running-config full', timeout=60)
            exp_line = 'system auto-policy-lookup interval %s' % periodValue
            if exp_line in response :
                break
            else:
                time.sleep(5)
        assert_true(exp_line in response)

    def checkFlowReclassificationPeriod(self):
        """
        Check flow re-classify period on Appliance
        """
        self.step.genStep('Check flow re-classify period %s on SPA:' % self.periodValue)
        response = self.spsessions[0].execute('show running-config full', timeout=60)
        exp_line = 'system auto-policy-lookup interval %s' % self.periodValue
        assert_true(exp_line in response)

    def verifyFlowsBeforeReclassfication(self,loop=5):
        self.step.genInfo('policy is : %s.' % self.policy)
        flag = False
        priority = self.priority1
        for i in range(loop):
            self.step.genStep('Loop [%s]----Check the original settings for the flows' % (i))
            details = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")['General']
            details_opt = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")['General']
            if self.policy == 'Route':
                self.step.genInfo('Excepted destination: %s,priority: %s. Actual destination: %s, priority: %s' % (self.tunnel1, priority, details['Route']['Tx Action'], details['Route']['Priority in Map']))
                if 'through' in details['Route']['Tx Action']:
                    if priority == details['Route']['Priority in Map']:
                        flag=True
                        break
                else:
                    if self.tunnel1==details['Route']['Tx Action'] and priority == details['Route']['Priority in Map']:
                        flag = True
                        break
            if self.policy == 'Opt':
                if compareApplianceVersion(self.spsessions[0],(lab_credentials.get('ip_0369') + '_84107')):
                    details_opt= self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")['Optimization']
                self.step.genInfo('Excepted priority: %s. Actual priority: %s' %(priority,details_opt['Optimization']['Priority in Map']))
                if priority == details_opt['Optimization']['Priority in Map']:
                    flag=True
                    break
            if self.policy == 'QoS':
                self.step.genInfo('Excepted priority: %s. Actual priority: %s' %(priority,details['QoS']['Priority in Map']))
                if priority == details['QoS']['Priority in Map']:
                    flag=True
                    break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        self.step.genInfo('The Flow ID is %s' % details['Stats']['Flow ID'])
        return details['Stats']['Flow ID']

    def verifyFlowsReclassficationWorks(self,flowID, loop=10):
        periodValue=int(self.periodValue)
        time.sleep(60)
        self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        time.sleep(periodValue)
        interval = periodValue / loop
        flag = False
        self.step.genInfo('interval: %s' % interval)
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")['General']
            details_opt = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")['General']
            if self.policy == 'Route':
                if 'Priority in Map (ACL)' in list(details['Route'].keys()):
                    self.step.genInfo('Excepted priority: %s. Actual priority: %s.' % (self.priority3, details['Route']['Priority in Map (ACL)']))
                    if self.priority3== details['Route']['Priority in Map (ACL)']:
                        flag = True
                        break
                else:
                    self.step.genInfo('Excepted priority: %s. Actual priority: %s.' % (self.priority2, details['Route']['Priority in Map']))
                    if self.priority1 == details['Route']['Priority in Map']:
                        flag = True
                        break

            if self.policy == 'Opt':
                if compareApplianceVersion(self.spsessions[0],(lab_credentials.get('ip_0369') + '_84107')):
                    details_opt= self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")['Optimization']

                if 'Priority in Map (ACL)' in list(details_opt['Optimization'].keys()):
                    self.step.genInfo('Excepted priority: %s. Actual priority: %s.' % (self.priority3, details_opt['Optimization']['Priority in Map (ACL)']))
                    if self.priority3== details_opt['Optimization']['Priority in Map (ACL)']:
                        flag = True
                        break
                else:
                    self.step.genInfo('Excepted priority: %s. Actual priority: %s.' % (self.priority2, details_opt['Optimization']['Priority in Map']))
                    if self.priority2 == details_opt['Optimization']['Priority in Map']:
                        flag = True
                        break

            if self.policy == 'QoS':
                if 'Priority in Map (ACL)' in list(details['QoS'].keys()):
                    self.step.genInfo('Excepted priority: %s. Actual priority: %s.' % (self.priority3, details['QoS']['Priority in Map (ACL)']))
                    if self.priority3== details['QoS']['Priority in Map (ACL)']:
                        flag = True
                        break
                else:
                    self.step.genInfo('Excepted priority: %s. Actual priority: %s.' % (self.priority2, details['QoS']['Priority in Map']))
                    if self.priority2 == details['QoS']['Priority in Map']:
                        flag = True
                        break

            self.step.genInfo('waiting for sleep: %ss' % interval)
            time.sleep(interval)
        assert_true(flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def systemVxoaAutoFlowReclassificationTemp(self):
        self.before()

        self.checkFlowReclassificationPeriod()

        self.step.genStep('Add a new %s Policy' % (self.policy))
        if self.policy == 'Route':
            self.configRoutePolicies(self.protocol,self.destination1,self.priority1)
        elif self.policy == 'Opt':
            self.configOptPolicy()
        elif self.policy == 'QoS':
            self.configQoSPolicy()

        self.sendTraffic()

        self.step.genStep('Check the original setting of the flow:')
        self.flowID=self.verifyFlowsBeforeReclassfication()

        self.step.genStep('Update the %s policy:' % self.policy)
        if self.policy == 'Route':
            self.updateRoutePolicies()
        elif self.policy == 'Opt':
            self.updateOptPolicy()
        elif self.policy == 'QoS':
            self.updateQoSPolicy()

        self.step.genStep('Verify Flows Results after/in Reclassification period: %s seconds' % self.periodValue)
        self.verifyFlowsReclassficationWorks(self.flowID)

        self.after()

    # Overload the 'tearDown_Case' method restore specified configuration related case
    def tearDown_Case(self):
        pass

    def tearDown(self):
        try:
            self.tearDown_Case()
            self.step.genStep('Restore settings.')
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            if self.protocol == 'icmp':
                pingAbort(self.tgs[0])
            if self.policy == 'Route':
                deleteRoutePolicies(self.spsessions[0])
            elif self.policy == 'Opt':
                self.spsessions[0].execute("no opt-map map1 %s" % self.priority1)
                self.spsessions[0].execute("no opt-map map1 %s" % self.priority2)
            elif self.policy == 'QoS':
                self.spsessions[0].execute("no qos-map map1 %s" % self.priority1)
                self.spsessions[0].execute("no qos-map map1 %s" % self.priority2)
            #if self.destination1 == 'auto-optimize' or self.destination2 == 'auto-optimize' or self.overlay_flag == 'yes':
            #    for num, sess in enumerate(self.spsessions):
            #        self.step.genStep("Restore 'Automatically include local subnets' to disable as default setting.")
            #        configLocalSubnetsSharing(sess, status='disable')
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
