import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_qos_policy_wan_qos_changed
]
class TestFlowReclassificationWorksWithQosPolicyWanQosChanged(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28166: Change WAN QoS, verify flow gets re-classified.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        #policy,Route,Opt,QoS
        self.policy=self.drive_data['policy'][2]
        self.protocol = self.drive_data['protocol'][2]
        self.wan_qos1 = 'trust-lan'
        self.wan_qos2 = 'be'

    def updateQoSPolicy(self):
        self.step.genInfo('Change QoS policy Wan QoS to %s' % self.wan_qos2)
        self.spsessions[0].execute("qos-map map1 %s set wan-qos %s" % (self.priority1,self.wan_qos2))

    def verifyFlowsBeforeReclassfication(self,loop=5):
        self.step.genInfo('policy is : %s with WAN DSCP Configured set to %s' % (self.policy,self.wan_qos1))
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Check the original settings for the flows' % (i))
            details = self.getFlowDetailRest(val=self.port[0])['General']
            self.step.genInfo('Excepted Priority: %s and Qos-WAN DSCP Configured: %s. Actual Priority: %s,Qos-WAN DSCP Configured: %s' %(self.priority1,self.wan_qos1,details['QoS']['Priority in Map'],details['QoS']['WAN DSCP Configured']))
            if self.wan_qos1 == details['QoS']['WAN DSCP Configured'] and self.priority1 == details['QoS']['Priority in Map']:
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
            details = self.getFlowDetailRest(val=self.port[0])['General']
            self.step.genInfo('Excepted Priority: %s and Qos-WAN DSCP Configured: %s. Actual Priority: %s,Qos-WAN DSCP Configured: %s' %(self.priority1,self.wan_qos2,details['QoS']['Priority in Map'],details['QoS']['WAN DSCP Configured']))
            if self.wan_qos2 == details['QoS']['WAN DSCP Configured'] and self.priority1 == details['QoS']['Priority in Map']:
                    flag=True
                    break
            self.step.genInfo('waiting for sleep: %ss' % interval)
            time.sleep(interval)
        assert_true(flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def test_FlowReclassificationWorksWithQosPolicyWanQosChanged(self):
        """
        Preconditions:
        1. Disable 'IP Id auto optimization' for ICMP flow reclassification
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add Qos Policy,set the wan qos to 'trust-lan'.
        3. Generate Traffic :ICMP
        4. Check the flow's Qos 'WAN DSCP Configured' is 'trust-lan'
        5. Change wan qos to 'be'
        6. Verify the flow's Qos 'WAN DSCP Configured' after Flows Reclassification is: 'be'.
        """
        self.systemVxoaAutoFlowReclassificationTemp()


