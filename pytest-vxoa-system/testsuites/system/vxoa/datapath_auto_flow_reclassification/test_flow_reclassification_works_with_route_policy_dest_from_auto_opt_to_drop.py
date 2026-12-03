import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_route_policy_dest_from_auto_opt_to_drop
]
class TestFlowReclassificationWorksWithRoutePolicyFromAutoOptToDrop(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-27945: Change Destination from auto optimize to drop, verify flow gets re-classified in 60 sec
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.destination1 = self.drive_data['destination'][3]
        self.destination2 = self.drive_data['destination'][2]
        resetTunnel(self.spsessions, self.sps)
        self.tunnel1 = getTunnelInfo(self.spsessions[0])['name']
        self.tunnel2 = self.drive_data['tunnel'][2]
        self.protocol = self.drive_data['protocol'][1]
        assert_true(self.verifyTunnelUp(tunnel=self.tunnel1))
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


            self.step.genInfo('waiting for sleep: %ss' % interval)
            time.sleep(interval)
        assert_true(flag)
        self.step.genInfo('waiting for sleep: %ss' % interval)
        if self.beyond9600:
            self.step.genInfo("disabling flowID verification as Flow ID will update as per VXOA-83776")
        else:
            assert_equal(flowID,details['Stats']['Flow ID'])

    def test_FlowReclassificationWorksWithRoutePolicyFromAutoOptToDrop(self):
        """
        Preconditions:
        1. Enable subnet sharing
        2. There are tunnels active between SPA and SPB.(e.g.gms_SEL4-VX1000A_SEL4-VX1000B)
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a new Route Policy,set the destination to 'auto optimize'.
        3. Generate Traffic :Non TCP accelerated Flows(e.g. UDP)
        4. Check the original tunnel is 'gms_SEL4-VX1000A_SEL4-VX1000B'.
        5. Update the route policy,set the destination to 'drop'.
        6. Verify the tunnel after Flows Reclassification is 'Policy drop' in 60 seconds.
        """
        self.systemVxoaAutoFlowReclassificationTemp()
