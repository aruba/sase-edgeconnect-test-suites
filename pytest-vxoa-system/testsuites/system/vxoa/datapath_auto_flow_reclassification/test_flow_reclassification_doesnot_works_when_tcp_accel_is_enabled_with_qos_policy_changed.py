import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_doesnot_work_when_tcp_accel_is_enabled_with_qos_policy_changed
]
class TestFlowReclassificationDoesnotWorkWhenTcpAccelIsEnabledWithQosPolicyPriorityChanged(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28308: Verify flow re-classification does not work when TCP acceleration is enabled, change QoS policy.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        #priority,10,30,5
        self.priority1 = self.drive_data['priority'][0]
        self.priority2= self.drive_data['priority'][2]
        #protocol,tcp,udp,icmp
        self.protocol = self.drive_data['protocol'][0]
        #destination,pass-through,pass-through-unshaped,drop,auto-optimize
        self.destination1 = self.drive_data['destination'][3]
        resetTunnel(self.spsessions, self.sps)
        self.tunnel1 = getTunnelInfo(self.spsessions[0])['name']
        assert_true(self.verifyTunnelUp(tunnel=self.tunnel1))
        #policy,Route,Opt,QoS
        self.policy=self.drive_data['policy'][2]
        deleteRoutePolicies(self.spsessions[0])

    def before(self):
        self.step.genStep("Add Opt policy priority: %s on appliance SPA and set TCP Accel to enable")
        self.configOptPolicy()

    def verifyFlowsBeforeReclassfication(self,loop=5):
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details=self.getFlowDetailRest(val= self.port[0])
            details_general=self.getFlowDetailRest(val= self.port[0])
            if compareApplianceVersion(self.spsessions[0],(lab_credentials.get('ip_0369') + '_84107')):
                details=details['Optimization']
                details_general=details_general['General']
            else:
                details=details['General']
                details_general=details_general['General']
            self.step.genInfo('Excepted QoS policy priority: %s, Opt policy priority: %s, TCP Acceleration Status: Yes. '
                              'Actual QoS policy priority: %s, Opt policy priority: %s, TCP Acceleration Status: %s, '
                              % (self.priority1, self.priority1, details_general['QoS']['Priority in Map'], details['Optimization']['Priority in Map'], details['Optimization']['TCP Acceleration Status']))
            if details_general['QoS']['Priority in Map'] == self.priority1 and details['Optimization']['Priority in Map'] == self.priority1 and details['Optimization']['TCP Acceleration Status'] == "Yes":
                flag=True
                break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        self.step.genInfo('The Flow ID is %s' % details_general['Stats']['Flow ID'])
        return details_general['Stats']['Flow ID']

    def verifyFlowsReclassficationWorks(self,flowID, loop=10):
        reclassified_flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val= self.port[0])['General']
            self.step.genInfo('Excepted QoS policy priority: %s. Actual QoS policy priority: %s.' % (self.priority1, details['Route']['Priority in Map']))
            if self.priority1 == details['QoS']['Priority in Map']:
                reclassified_flag=False
            elif self.priority2 == details['QoS']['Priority in Map']:
                reclassified_flag = True
            assert_false(reclassified_flag)
            self.step.genInfo('waiting for sleep: 10s and recheck the result.')
            time.sleep(10)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def test_FlowReclassificationDoesnotWorkWhenTcpAccelIsEnabledWithQosPolicyPriorityChanged(self):
        """
        Preconditions:
        1. Enable subnet sharing
        2. There are tunnels active between SPA and SPB.(e.g.gms_SEL4-VX1000A_SEL4-VX1000B)
        3. Remove the route policies except for the default one '65535'.
        Steps:
        1. Add Opt policy priority: 10 on appliance SPA and set TCP Accel to enable
        2. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        3. Add a new QoS Policy priority 10.
        4. Generate Traffic(TCP):tga->tgb
        5. verify the data from flow details:
            - QoS policy priority is '10'.
            - Opt policy priority is '10'.
            - Optimization-TCP Acceleration Status is 'Yes'
        6. Update the QoS policy priority,modify the priority from '10' to '5'.
        7. Verify flow re-classification does not work, so the QoS policy priority is still '10' after 60 seconds.
        """
        self.systemVxoaAutoFlowReclassificationTemp()


    def tearDown_Case(self):
        self.spsessions[0].execute("no opt-map map1 %s" % self.priority2)
