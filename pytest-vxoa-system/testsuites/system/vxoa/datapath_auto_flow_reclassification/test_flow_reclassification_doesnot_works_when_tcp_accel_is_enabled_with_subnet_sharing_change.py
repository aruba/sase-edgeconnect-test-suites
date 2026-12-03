import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.systemtest_vxoa_flowreclassify_min_reg,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_doesnot_works_when_tcp_accel_is_enabled_with_subnet_sharing_change
]
class TestFlowReclassificationDoesnotWorksWhenTcpAccelIsEnabledWithSubnetSharingChange(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28331: Verify flow re-classification does not work when TCP acceleration is enabled with Subnet sharing change.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        #priority,10,30,5,default
        self.priority1 = self.drive_data['priority'][3]
        resetTunnel(self.spsessions, self.sps)
        #tunnel,pass-through,pass-through-unshaped,Policy drop
        self.tunnel1 = getTunnelInfo(self.spsessions[0])['name']
        #self.tunnel1 = self.drive_data['tunnel'][0]
        self.tunnel2 = self.drive_data['tunnel'][0]
        self.protocol = self.drive_data['protocol'][0]
        assert_true(self.verifyTunnelUp(tunnel=self.tunnel1))

    # Overlay the 'before' method to do some pre-setup
    def before(self):
        self.step.genStep("Add Opt policy priority: %s on appliance SPA and set TCP Accel to enable")
        self.configOptPolicy()
        self.step.genStep('Disable IP ID auto optimization and TCP auto opt')
        for i,sess in enumerate(self.spsessions):
            sess.execute("system auto-ipid disable")
            sess.execute("system auto-syn disable")
        self.step.genStep('Enable subnet sharing')
        self.configSubnetSharing('enable')

    def configRoutePolicies(self, protocol,destination,priority):
        deleteRoutePolicies(self.spsessions[0])

    def updateRoutePolicies(self):
        self.configSubnetSharing('disable')

    def verifyFlowsBeforeReclassfication(self,loop=5):
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Check the original settings for the flows' % (i))
            details=self.getFlowDetailRest(val= self.port[0])
            details_general=self.getFlowDetailRest(val= self.port[0])
            if compareApplianceVersion(self.spsessions[0],(lab_credentials.get('ip_0369') + '_84107')):
                details=details['Optimization']
                details_general=details_general['General']
            else:
                details=details['General']
                details_general=details_general['General']

            self.step.genInfo('Excepted destination: %s,route policy priority: %s, TCP Acceleration Status: Yes. Actual destination: %s, route policy priority: %s, TCP Acceleration Status: %s.'
                              % (self.tunnel1, self.priority1, details_general['Route']['Tx Action'], details_general['Route']['Priority in Map'], details['Optimization']['TCP Acceleration Status']))
            if self.tunnel1== details_general['Route']['Tx Action'] and self.priority1 == details_general['Route']['Priority in Map'] and details['Optimization']['TCP Acceleration Status'] == "Yes":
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
            self.step.genInfo('Excepted destination: %s. Actual destination: %s.' % (self.tunnel1, details['Route']['Tx Action']))
            if self.tunnel1== details['Route']['Tx Action'] and self.priority1 == details['Route']['Priority in Map']:
                reclassified_flag=False
            else:
                reclassified_flag = True
            assert_false(reclassified_flag)
            self.step.genInfo('waiting for sleep: 10s and recheck the result.')
            time.sleep(10)
        assert_equal(flowID,details['Stats']['Flow ID'])


    def test_FlowReclassificationDoesnotWorksWhenTcpAccelIsEnabledWithSubnetSharingChange(self):
        """
        Preconditions:
        1. Disable IP ID auto optimization and TCP auto opt.
            -system auto-ipid disable
            -system auto-syn disable
        2. There are tunnels active between SPA and SPB.(e.g.gms_SEL4-VX1000A_SEL4-VX1000B)
        3. Remove the route policies except for the default one '65535'.
        Steps:
        1. Add Opt policy priority: 10 on appliance SPA and set TCP Accel to enable
        2. Enable subnet sharing settings
            -Enable 'Use shared subnet information'
            -Enable 'Automatically include local subnets'
        3. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        4. Generate Traffic (TCP):tga->tgb
        5. Verify the data from flow details:
            - Route policy priority is 'default'.
            - Opt policy priority is '10'.
            - Optimization-TCP Acceleration Status is 'Yes'
            - Outbound tunnel is 'gms_SEL4-VX1000A_SEL4-VX1000B'
        6. Change subnet sharing settings to disable.
        7. Verify flow re-classification does not work, so the outbound tunnel is still  'gms_SEL4-VX1000A_SEL4-VX1000B' instead of 'pass-through'
        """
        self.systemVxoaAutoFlowReclassificationTemp()

    def tearDown_Case(self):
        self.spsessions[0].execute("no opt-map map1 %s" % self.priority2)
        for num, sess in enumerate(self.spsessions):
            self.step.genInfo("Restore 'Use shared subnet information' to enable as default setting.")
            #self.step.genInfo("Restore 'Use shared subnet information' to enable and 'Automatically include local subnets' to disable as default setting.")
            #configLocalSubnetsSharing(sess, status='disable')
            configSubnetsSharing(sess, status='enable')
            self.step.genInfo("Restore 'IP ID auto optimization and TCP auto opt' to enable as default setting.")
            sess.execute("system auto-ipid enable")
            sess.execute("system auto-syn enable")
