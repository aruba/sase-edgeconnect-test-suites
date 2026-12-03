import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.systemtest_vxoa_flowreclassify_min_reg,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_route_policy_fallback_from_passthr_to_drop
]
class TestFlowReclassificationWorksWithRoutePolicyFallbackFromPassthrToDrop(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28012: Change fallback from pass through to drop, verify flow gets re-classified in 60 second.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.destination1 = self.drive_data['destination'][3]
        self.destination2 = self.drive_data['destination'][1]
        resetTunnel(self.spsessions, self.sps)
        self.tunnel = getTunnelInfo(self.spsessions[0])['name']
        self.tunnel1 = self.drive_data['tunnel'][0]
        self.tunnel2 = self.drive_data['tunnel'][2]
        self.spsessions[0].execute("interface tunnel %s admin down" % self.tunnel)
        self.fallback2=self.drive_data['fallback'][2]
        #protocol,tcp,udp,icmp
        self.protocol = self.drive_data['protocol'][1]
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))

    def updateRoutePolicies(self):
        self.spsessions[0].execute("route-map map1 %s set auto-optimize if-down %s" % (self.priority1,self.fallback2))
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
            self.step.genInfo("disabling flowID verification as Flow ID will update as per VXOA-83776")
        else:
            assert_equal(flowID,details['Stats']['Flow ID'])

    def test_FlowReclassificationWorksWithRoutePolicyFallbackFromPassthrToDrop(self):
        """
        Preconditions:
        1. Enable subnet sharing
        2. There are tunnels between SPA and SPB(e.g.gms_SEL4-VX1000A_SEL4-VX1000B) and the status are down.
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a new Route Policy,set the destination to 'auto optimize',the Fallback to 'pass-through'.
        3. Generate Traffic :UDP
        4. Check the original tunnel is 'pass-through'.
        5. Update the route policy,set the Fallback to 'drop'.
        6. Verify the tunnel after Flows Reclassification is 'Policy drop' in 60 seconds.
        """
        self.systemVxoaAutoFlowReclassificationTemp()

    def tearDown_Case(self):
        self.step.genStep("Reset tunnels.")
        resetTunnel(self.spsessions, self.sps)