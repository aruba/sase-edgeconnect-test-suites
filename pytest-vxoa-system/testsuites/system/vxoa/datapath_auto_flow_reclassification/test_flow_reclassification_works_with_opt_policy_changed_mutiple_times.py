import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_opt_policy_changed_multiple_times
]
class TestFlowReclassificationWorksWithOptPolicyChangedMultipleTimes(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28112: Change Opt policy multiple times when flow is active, verify auto flow-reclassification works.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        self.priority2 = self.drive_data['priority'][3]
        #policy,Route,Opt,QoS
        self.policy=self.drive_data['policy'][1]
        self.protocol = self.drive_data['protocol'][2]
        self.update=1
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.ips = [self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']]

    def verifyFlowsBeforeReclassfication(self,loop=5):
        self.step.genInfo('policy is %s with Priority is %s,Network Memory is \'Balanced\',Payload Compression is \'Yes\'' % (self.policy,self.priority1))
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Check the original settings for the flows' % (i))
            details = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")
            details_opt= self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")
            if compareApplianceVersion(self.spsessions[0],(lab_credentials.get('ip_0369') + '_84107')):
                details=details['General']
                details_opt=details_opt['Optimization']
            else:
                details=details['General']
                details_opt=details_opt['General']
            self.step.genInfo('Excepted Priority: %s,Optimization-Network Memory: Balanced,Payload Compression: Yes'
                              'Actual Priority: %s,Optimization-Network Memory: %s,Payload Compression: %s'
                              % (self.priority1,details_opt['Optimization']['Priority in Map'],details_opt['Optimization']['Network Memory'],details_opt['Optimization']['Payload Compression']))
            if self.priority1 == details_opt['Optimization']['Priority in Map'] and details_opt['Optimization']['Network Memory'] == 'Balanced' and details_opt['Optimization']['Payload Compression'] == 'Yes':
                    flag=True
                    break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        self.step.genInfo('The Flow ID is %s' % details['Stats']['Flow ID'])
        return details['Stats']['Flow ID']

    def updateOptPolicy(self):
        if self.update == 1 :
            self.step.genInfo('Change Opt policy protocol which will deny the ICMP flow.')
            self.spsessions[0].execute("opt-map map1 %s match matchstr protocol:tcp " % self.priority1)
        if self.update == 2 :
            self.step.genInfo('Restore protocol-specific to none and change the Network Memory from balanced to disable')
            self.spsessions[0].execute("opt-map map1 %s match matchstr any" % self.priority1)
            self.spsessions[0].execute("opt-map map1 %s set network-memory disable" % self.priority1)
        if self.update == 3 :
            self.step.genInfo('Restore Network Memory to balanced and change the Payload Compression from enable to disable')
            self.spsessions[0].execute("opt-map map1 %s set network-memory balanced" % self.priority1)
            self.spsessions[0].execute("opt-map map1 %s set payload disable " % self.priority1)
        if self.update == 4:
            self.step.genInfo('Restore Payload Compression to enable and change Opt policy Interface to lan1')
            self.spsessions[0].execute("opt-map map1 %s set payload enable" % self.priority1)
            self.spsessions[0].execute("opt-map map1 %s match matchstr vlan:lan1" % self.priority1)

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
            details = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")
            details_opt= self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")
            if compareApplianceVersion(self.spsessions[0],(lab_credentials.get('ip_0369') + '_84107')):
                details=details['General']
                details_opt=details_opt['Optimization']
            else:
                details=details['General']
                details_opt=details_opt['General']
            if self.update == 1:
                self.step.genInfo('Excepted Priority: %s. Actual Priority: %s' % (self.priority2, details_opt['Optimization']['Priority in Map']))
                if self.priority2 == details_opt['Optimization']['Priority in Map']:
                    flag=True
                    break
            elif self.update == 2:
                self.step.genInfo('Excepted Priority: %s and Optimization-Network Memory: Disabled. Actual Priority: %s,Optimization-Network Memory: %s' % (self.priority1, details_opt['Optimization']['Priority in Map'],details_opt['Optimization']['Network Memory']))
                if details_opt['Optimization']['Network Memory'] == 'Disabled':
                    flag=True
                    break
            elif self.update == 3:
                self.step.genInfo('Excepted Priority: %s and Optimization-Payload Compression: No. Actual Priority: %s,Optimization-Payload Compression: %s' % (self.priority1, details_opt['Optimization']['Priority in Map'],details_opt['Optimization']['Payload Compression']))
                if details_opt['Optimization']['Payload Compression'] == 'No':
                    flag=True
                    break
            elif self.update == 4:
                self.step.genInfo('Excepted Priority: %s. Actual Priority: %s' % (self.priority1, details_opt['Optimization']['Priority in Map']))
                if self.priority2 == details_opt['Optimization']['Priority in Map']:
                    flag=True
                    break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def after(self):
        self.update=2
        self.updateOptPolicy()
        self.verifyFlowsReclassficationWorks(self.flowID)
        self.update=3
        self.updateOptPolicy()
        self.verifyFlowsReclassficationWorks(self.flowID)
        self.update=4
        self.updateOptPolicy()
        self.verifyFlowsReclassficationWorks(self.flowID)

    def test_FlowReclassificationWorksWithOptPolicyChangedMultipleTimes(self):
        """
        Preconditions:
        1. Disable 'IP Id auto optimization' for ICMP flow reclassification
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a new Opt Policy,set the priority to '10'.
        3. Generate Traffic :ICMP
        4. Check the flow's Opt policy Priority is '10'.
        5. Change Opt policy multiple times:
            a.opt-map map1 10 match matchstr protocol:tcp
            b.opt-map map1 10 set protocol-specific none
              opt-map map1 10 set network-memory disable
            c.opt-map map1 10 set network-memory balanced
              opt-map map1 10 set payload disable
            d.opt-map map1 10 set payload enable
              opt-map map1 10 match matchstr vlan:lan1
        6. Verify the results:
            a.Verify the flow's Optimization Priority after Flows Reclassification is: 'default'
            b.Verify the flow's Optimization-Network Memory after Flows Reclassification is: 'Disabled'
            c.Verify the flow's Optimization-Payload Compression after Flows Reclassification is: 'No'
            d.Verify the flow's Optimization Priority after Flows Reclassification is: 'default'
        """
        self.systemVxoaAutoFlowReclassificationTemp()


