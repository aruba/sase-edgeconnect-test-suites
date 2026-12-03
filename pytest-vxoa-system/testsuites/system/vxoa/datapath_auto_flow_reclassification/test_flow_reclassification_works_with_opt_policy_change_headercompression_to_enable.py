import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.systemtest_vxoa_flowreclassify_min_reg,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_opt_policy_change_headercompression_to_enable
]
class TestFlowReclassificationWorksWithOptPolicyChangeHeaderCompressionToEnable(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28107: Enable IP header Compression, verify flow gets re-classified.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        #policy,Route,Opt,QoS
        self.policy=self.drive_data['policy'][1]
        self.protocol = self.drive_data['protocol'][2]
        self.header_compression_cfg = ['enable','disable']
        self.header_Compression_value = ['Yes','No']
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.ips = [self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']]


    def configOptPolicy(self):
        self.spsessions[0].execute("no opt-map map1 %s" % self.priority1)
        self.step.genStep("Add Opt policy on appliance SPA")
        self.spsessions[0].execute('opt-map map1 %s match matchstr any' % self.priority1)
        self.step.genStep('Set IP header Compression to disabled')
        self.spsessions[0].execute('opt-map map1 %s set protocol-specific none network-memory balanced payload enable header %s tcp enable' % (self.priority1,self.header_compression_cfg[1]))

    def updateOptPolicy(self):
            self.step.genInfo('Update the IP header Compression from %s to %s' % (self.header_compression_cfg[1], self.header_compression_cfg[0]))
            self.spsessions[0].execute("opt-map map1 %s set header %s " % (self.priority1,self.header_compression_cfg[0]))

    def verifyFlowsBeforeReclassfication(self,loop=5):
        self.step.genInfo('policy is : %s with IP header Compression set to %s' % (self.policy,self.header_compression_cfg[1]))
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Check the original settings for the flows' % (i))
            details = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")
            details_general= self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")
            if compareApplianceVersion(self.spsessions[0],(lab_credentials.get('ip_0369') + '_84107')):
                details=details['General']
                details_general=details_general['Optimization']
            else:
                details=details['General']
                details_general=details_general['General']

            self.step.genInfo('Excepted Priority: %s and Optimization-Header Compression: %s. Actual Priority: %s,Optimization-Header Compression: %s' %(self.priority1,self.header_Compression_value[0],details_general['Optimization']['Priority in Map'],details_general['Optimization']['Header Compression']))
            if self.header_Compression_value[1] == details_general['Optimization']['Header Compression'] and self.priority1 == details_general['Optimization']['Priority in Map']:
                    flag=True
                    break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        self.step.genInfo('The Flow ID is %s' % details['Stats']['Flow ID'])
        return details['Stats']['Flow ID']

    def verifyFlowsReclassficationWorks(self, flowID, loop=10):
        periodValue=int(self.periodValue)
        self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        time.sleep(periodValue)
        interval = periodValue / loop
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")
            details_general= self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")
            if compareApplianceVersion(self.spsessions[0],(lab_credentials.get('ip_0369') + '_84107')):
                details=details['General']
                details_general=details_general['Optimization']
            else:
                details=details['General']
                details_general=details_general['General']

            self.step.genInfo('Excepted Priority: %s and Optimization-Header Compression: %s. Actual Priority: %s,Optimization-Header Compression: %s' % (self.priority1, self.header_Compression_value[0], details_general['Optimization']['Priority in Map'],details_general['Optimization']['Header Compression']))
            if self.header_Compression_value[0] == details_general['Optimization']['Header Compression']:
               flag=True
               break
            self.step.genInfo('waiting for sleep: %ss' % interval)
            time.sleep(interval)
        assert_true(flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def test_FlowReclassificationWorksWithOptPolicyChangeHeaderCompressionToEnable(self):
        """
        Preconditions:
        1. Disable 'IP Id auto optimization' for ICMP flow reclassification
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add Opt Policy,set the priority to '10' and 'Header Compression' to 'disable'.
        3. Generate Traffic :ICMP
        4. Check the flow's Opt policy Priority is '10' and 'Header Compression' is 'No'.
        5. Change Opt policy priority 'Header Compression' to 'enable'.
        6. Check the flow's Opt policy Priority is '10' and 'Header Compression' is 'Yes' after Flows Reclassification.
        """
        self.systemVxoaAutoFlowReclassificationTemp()


