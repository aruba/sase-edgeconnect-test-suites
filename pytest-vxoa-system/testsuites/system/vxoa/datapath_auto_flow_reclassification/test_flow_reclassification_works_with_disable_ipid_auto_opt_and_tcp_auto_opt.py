import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_disable_ipid_auto_opy_and_tcp_auto_opt
]
class TestFlowReclassificationWorksWithDisableIPIDAutoOptAndTCPAutoOpt(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28051: Disable IP ID auto optimization and TCP auto opt on system page, start flow, flow is pass through, enable subnet sharing, flow should be in tunnel.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        #priority,10,30,5,default
        self.priority1 = self.drive_data['priority'][3]
        resetTunnel(self.spsessions, self.sps)
        self.tunnel1 = self.drive_data['tunnel'][0]
        self.tunnel2 = getTunnelInfo(self.spsessions[0])['name']
        self.protocol = self.drive_data['protocol'][2]
        assert_true(self.verifyTunnelUp(tunnel=self.tunnel2))
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.ips = [self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']]

    # Overlay the 'before' method to do some pre-setup
    def before(self):
        self.step.genStep('Disable IP ID auto optimization and TCP auto opt')
        self.spsessions[0].execute("system auto-ipid disable")
        self.spsessions[0].execute("system auto-syn disable")
        self.step.genStep('Disable subnet sharing')
        self.configSubnetSharing('disable')

    def configRoutePolicies(self, protocol,destination,priority):
        deleteRoutePolicies(self.spsessions[0])

    def updateRoutePolicies(self):
        self.configSubnetSharing('enable')

    def verifyFlowsBeforeReclassfication(self,loop=5):
        self.step.genInfo('policy is : %s.' % self.policy)
        flag = False
        priority = self.priority1
        for i in range(loop):
            self.step.genStep('Loop [%s]----Check the original settings for the flows' % (i))
            details = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")['General']
            self.step.genInfo('Excepted destination: %s,priority: %s. Actual destination: %s, priority: %s' % (self.tunnel1, priority, details['Route']['Tx Action'], details['Route']['Priority in Map']))
            if self.tunnel1== details['Route']['Tx Action'] and priority == details['Route']['Priority in Map']:
               flag=True
               break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        self.step.genInfo('The Flow ID is %s' % details['Stats']['Flow ID'])
        return details['Stats']['Flow ID']

    def verifyFlowsReclassficationWorks(self,flowID, loop=10):
        periodValue=int(self.periodValue)
        self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        time.sleep(periodValue)
        interval = periodValue / loop
        flag = False
        self.step.genInfo('interval: %s' % interval)
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")['General']
            self.step.genInfo('Excepted destination: %s. Actual destination: %s.' % (self.tunnel2, details['Route']['Tx Action']))
            if self.tunnel2== details['Route']['Tx Action']:
                flag=True
                break
            self.step.genInfo('waiting for sleep: %ss' % interval)
            time.sleep(interval)
        assert_true(flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def test_FlowReclassificationWorksWithDisableIPIDAutoOptAndTCPAutoOpt(self):
        """
        Preconditions:
        1. There are tunnels active between SPA and SPB.(e.g.gms_SEL4-VX1000A_SEL4-VX1000B)
        Steps:
        1. Disable IP ID auto optimization and TCP auto opt on system pag
        2. Disable subnet sharing
        3. Generate Traffic :Non TCP accelerated Flows(e.g. ICMP)
        4. Check the original tunnel is 'pass through'.
        5. Enable subnet sharing.
        6. Verify the flow should be in tunnel 'gms_SEL4-VX1000A_SEL4-VX1000B'.
        """
        self.systemVxoaAutoFlowReclassificationTemp()

    def tearDown_Case(self):
        for num, sess in enumerate(self.spsessions):
            self.step.genInfo("Restore 'Use shared subnet information' to enable as default setting.")
            #self.step.genInfo("Restore 'Automatically include local subnets' to disable and 'Use shared subnet information' to enable as default setting.")
            #configLocalSubnetsSharing(sess, status='disable')
            configSubnetsSharing(sess, status='enable')
        self.step.genInfo("Restore 'IP ID auto optimization and TCP auto opt' to enable as default setting.")
        self.spsessions[0].execute("system auto-ipid enable")
        self.spsessions[0].execute("system auto-syn enable")
