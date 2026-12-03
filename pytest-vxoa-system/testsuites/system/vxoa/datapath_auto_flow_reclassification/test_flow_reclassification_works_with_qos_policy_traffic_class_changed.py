import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.systemtest_vxoa_flowreclassify_min_reg,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_qos_policy_traffic_class_changed
]
class TestFlowReclassificationWorksWithQosPolicyTrafficClassChanged(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28150: Change Traffic Class, verify flow gets re-classified.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        #policy,Route,Opt,QoS
        self.policy=self.drive_data['policy'][2]
        self.protocol = self.drive_data['protocol'][2]
        self.traffic_class_configured1 = '1'
        self.traffic_class_configured2 = '2'
        self.sp_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.ips = [self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']]

    def updateQoSPolicy(self):
        self.step.genInfo('Change QoS policy traffic class to %s' % self.traffic_class_configured2)
        self.spsessions[0].execute("qos-map map1 %s set traffic-class %s" % (self.priority1,self.traffic_class_configured2))

    def verifyFlowsBeforeReclassfication(self,loop=5):
        self.step.genInfo('policy is : %s with Traffic Class Configured set to %s' % (self.policy,self.traffic_class_configured1))
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Check the original settings for the flows' % (i))
            details = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")['General']
            if self.sp_version > 814 or self.sp_version == 0:
                self.step.genInfo('Excepted Priority: %s and Qos-Traffic Class Configured: %s. Actual Priority: %s,Qos-Traffic Class Configured: %s' %(self.priority1,self.traffic_class_configured1,details['QoS']['Priority in Map'],details['QoS']['Traffic Class Configured']))
                if self.traffic_class_configured1 == details['QoS']['Traffic Class Configured'] and self.priority1 == details['QoS']['Priority in Map']:
                    flag=True
                    break
            else:
                self.step.genInfo('Excepted Priority: %s and Qos-Traffic Class Configured: %s. Actual Priority: %s,Qos-Traffic Class Configured: %s' %(self.priority1,self.traffic_class_configured1,details['QoS']['Priority in Map'],details['QoS']['Traffic Class']))
                if self.traffic_class_configured1 == details['QoS']['Traffic Class'] and self.priority1 == details['QoS']['Priority in Map']:
                    flag=True
                    break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        self.step.genInfo('The Flow ID is %s' % details['Stats']['Flow ID'])
        return details['Stats']['Flow ID']

    def verifyFlowsReclassficationWorks(self, flowID, loop=10):
        """
        :param flowID:
        :return: None
        """
        periodValue=int(self.periodValue)
        self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        time.sleep(periodValue)
        interval = periodValue / loop
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")['General']
            if self.sp_version > 814 or self.sp_version == 0:
                self.step.genInfo('Excepted Priority: %s and Qos-Traffic Class Configured: %s. Actual Priority: %s,Qos-Traffic Class Configured: %s' %(self.priority1,self.traffic_class_configured2,details['QoS']['Priority in Map'],details['QoS']['Traffic Class Configured']))
                if self.traffic_class_configured2 == details['QoS']['Traffic Class Configured'] and self.priority1 == details['QoS']['Priority in Map']:
                    flag=True
                    break
            else:
                self.step.genInfo('Excepted Priority: %s and Qos-Traffic Class Configured: %s. Actual Priority: %s,Qos-Traffic Class Configured: %s' %(self.priority1,self.traffic_class_configured2,details['QoS']['Priority in Map'],details['QoS']['Traffic Class']))
                if self.traffic_class_configured2 == details['QoS']['Traffic Class'] and self.priority1 == details['QoS']['Priority in Map']:
                    flag=True
                    break
            self.step.genInfo('waiting for sleep: %ss' % interval)
            time.sleep(interval)
        assert_true(flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def test_FlowReclassificationWorksWithQosPolicyTrafficClassChanged(self):
        """
        Preconditions:
        1. Disable 'IP Id auto optimization' for ICMP flow reclassification
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add Qos Policy,set the traffic class to '1'.
        3. Generate Traffic :ICMP
        4. Check the flow's Qos 'Traffic Class Configured' is '1'
        5. Change traffic class to '2'
        6. Verify the flow's Qos 'Traffic Class Configured' after Flows Reclassification is: '2'.
        """
        self.systemVxoaAutoFlowReclassificationTemp()


