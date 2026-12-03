import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_qos_policy_changed_multiple_times
]
class TestFlowReclassificationWorksWithQoSPolicyChangedMultipleTimes(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28176: Change QoS policy multiple times when flow is active, verify auto flow-reclassification works.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        self.priority2 = self.drive_data['priority'][2]
        #policy,Route,QoS,QoS
        self.policy=self.drive_data['policy'][2]
        self.protocol = self.drive_data['protocol'][2]
        self.update=1
        self.sp_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.ips = [self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']]

    def verifyFlowsBeforeReclassfication(self,loop=5):
        self.step.genInfo('policy is %s with Priority is %s,Qos-traffic class is \'1\',LAN DSCP Configured is \'trust-lan\', WAN DSCP Configured is \'trust-lan\'' % (self.policy,self.priority1))
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Check the original settings for the flows' % (i))
            details = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")['General']
            if self.sp_version > 814 or self.sp_version == 0:
                self.step.genInfo('Excepted Priority: %s,QoS-traffic class: 1,LAN DSCP Configured: trust-lan,WAN DSCP Configured: trust-lan. '
                              'Actual Priority: %s,QoS-traffic class: %s,LAN DSCP Configured: %s,WAN DSCP Configured: %s'
                              % (self.priority1,details['QoS']['Priority in Map'],details['QoS']['Traffic Class Configured'],details['QoS']['LAN DSCP Configured'],details['QoS']['WAN DSCP Configured']))
                if self.priority1 == details['QoS']['Priority in Map'] and details['QoS']['Traffic Class Configured'] == '1' and details['QoS']['LAN DSCP Configured'] == 'trust-lan' and details['QoS']['WAN DSCP Configured'] == 'trust-lan':
                    flag=True
                    break
            else:
                self.step.genInfo('Excepted Priority: %s,QoS-traffic class: 1,LAN DSCP Configured: trust-lan,WAN DSCP Configured: trust-lan. '
                              'Actual Priority: %s,QoS-traffic class: %s,LAN DSCP Configured: %s,WAN DSCP Configured: %s'
                              % (self.priority1,details['QoS']['Priority in Map'],details['QoS']['Traffic Class'],details['QoS']['LAN DSCP Configured'],details['QoS']['WAN DSCP Configured']))
                if self.priority1 == details['QoS']['Priority in Map'] and details['QoS']['Traffic Class'] == '1' and details['QoS']['LAN DSCP Configured'] == 'trust-lan' and details['QoS']['WAN DSCP Configured'] == 'trust-lan':
                    flag=True
                    break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        self.step.genInfo('The Flow ID is %s' % details['Stats']['Flow ID'])
        return details['Stats']['Flow ID']

    def updateQoSPolicy(self):
        if self.update == 1 :
            self.step.genInfo('Change QoS policy priority to %s' % self.priority2)
            self.spsessions[0].execute("qos-map map1 %s modify-priority %s" % (self.priority1,self.priority2))
        if self.update == 2 :
            self.step.genInfo('Change the traffic class from 1 to 2')
            self.spsessions[0].execute("qos-map map1 %s set traffic-class 2" % self.priority2)
        if self.update == 3 :
            self.step.genInfo('Change the LAN DSCP Configured from trust-lan to be')
            self.spsessions[0].execute("qos-map map1 %s set lan-qos be" % self.priority2)
        if self.update == 4:
            self.step.genInfo('Change the WAN DSCP Configured from trust-lan to be')
            self.spsessions[0].execute("qos-map map1 %s set wan-qos be" % self.priority2)

    def verifyFlowsReclassficationWorks(self, flowID, loop=15):
        """
        :param flowID:
        :return: None
        """
        periodValue=int(self.periodValue)
        self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        time.sleep(periodValue)
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")['General']
            if self.update == 1:
                self.step.genInfo('Excepted Priority: %s. Actual Priority: %s' % (self.priority2, details['QoS']['Priority in Map']))
                if self.priority2 == details['QoS']['Priority in Map']:
                    flag=True
                    break
            elif self.update == 2:
                if self.sp_version > 814 or self.sp_version == 0:
                    self.step.genInfo('Excepted QoS-traffic class: 2. Actual QoS-traffic class: %s' % details['QoS']['Traffic Class Configured'])
                    if details['QoS']['Traffic Class Configured'] == '2':
                        flag=True
                        break
                else:
                    self.step.genInfo('Excepted QoS-traffic class: 2. Actual QoS-traffic class: %s' % details['QoS']['Traffic Class'])
                    if details['QoS']['Traffic Class'] == '2':
                        flag=True
                        break
            elif self.update == 3:
                self.step.genInfo('Excepted QoS-LAN DSCP Configured: be. Actual QoS-LAN DSCP Configured: %s' % details['QoS']['LAN DSCP Configured'])
                if details['QoS']['LAN DSCP Configured'] == 'be':
                    flag=True
                    break
            elif self.update == 4:
                self.step.genInfo('Excepted QoS-WAN DSCP Configured: be. Actual QoS-WAN DSCP Configured: %s' % details['QoS']['WAN DSCP Configured'])
                if details['QoS']['WAN DSCP Configured'] == 'be':
                    flag=True
                    break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def after(self):
        self.update=2
        self.updateQoSPolicy()
        self.verifyFlowsReclassficationWorks(self.flowID)
        self.update=3
        self.updateQoSPolicy()
        self.verifyFlowsReclassficationWorks(self.flowID)
        self.update=4
        self.updateQoSPolicy()
        self.verifyFlowsReclassficationWorks(self.flowID)

    def test_FlowReclassificationWorksWithQoSPolicyChangedMultipleTimes(self):
        """
        Preconditions:
        1. Disable 'IP Id auto optimization' for ICMP flow reclassification
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a new QoS Policy,set the priority to '10'.
        3. Generate Traffic :ICMP
        4. Check the flow's QoS policy Priority is '10'.
        5. Change QoS policy multiple times:
            a.qos-map map1 10 set priority 5
            b.qos-map map1 5 set traffic-class 2
            c.qos-map map1 5 set lan-qos be
            d.qos-map map1 5 set wan-qos be
        6. Verify the results:
            a.Verify the flow's Qos Priority after Flows Reclassification is: '5'
            b.Verify the flow's Qos-Traffic Class Configured after Flows Reclassification is: '2'
            c.Verify the flow's Qos-LAN DSCP Configured after Flows Reclassification is: 'be'
            d.Verify the flow's Qos-WAN DSCP Configured after Flows Reclassification is: 'be'
        """
        self.systemVxoaAutoFlowReclassificationTemp()


