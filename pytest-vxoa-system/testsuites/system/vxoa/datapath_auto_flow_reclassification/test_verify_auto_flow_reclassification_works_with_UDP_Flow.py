import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.systemtest_vxoa_flowreclassify_min_reg,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_verify_auto_flow_reclassification_works_with_udp_flow
]
class TestVerifyAutoFlowReclassificationWorksWithUDPFlow(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-27037: Verify UDP flow with flow reclassification enabled
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.protocol = self.drive_data['protocol'][1]
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))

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
        if self.beyond9600:
            self.step.genInfo("disabling flowID verification as Flow ID will update as per VXOA-84688")
        else:
            assert_equal(flowID,details['Stats']['Flow ID'])

    def test_VerifyAutoFlowReclassificationWorksWithUDPFlow(self):
        """
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a new Route Policy,set the destination to 'pass-through'.
        3. Generate Traffic :UDP
        4. Check the original tunnel is 'pass-through'.
        5. update the route policy,set the destination to 'drop'.
        6. Verify the tunnel after Flows Reclassfication is 'Policy drop' in 60 seconds.
        """
        self.systemVxoaAutoFlowReclassificationTemp()


