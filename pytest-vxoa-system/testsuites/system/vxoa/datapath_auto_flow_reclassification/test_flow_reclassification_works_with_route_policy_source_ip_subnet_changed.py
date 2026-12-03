import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_route_policy_source_ip_subnet_changed
]
class TestFlowReclassificationWorksWithSourceIPSubnetChanged(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-27794: Change route policy Source IP/Subnet while flow is going through, verify flow get re-classified in 60 seconds
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        self.priority2= self.drive_data['priority'][2]
        self.tgs = createAllTgInfos()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tga_eth1_ip = self.tb_para['TG1_DPIP']
        self.tgb_eth1_ip = self.tb_para['TG2_DPIP']
        self.source_ip_subnet1 = self.generateIpSubnet(self.tga_eth1_ip)
        self.source_ip_subnet2=self.generateIpSubnet(self.tgb_eth1_ip)

    def generateIpSubnet(self,eth1_ip):
        return '.'.join(re.split(r'\.',eth1_ip)[0:3]) + ".0/24"

    def updateRoutePolicies(self):
        #route-map map1 10 match matchstr src_ip:<redacted-ip>/24
        self.step.genStep('Add a lower route policy priority with priority : %s,soruce ip/subnet match tga\'s eth1 IP.' % self.priority2)
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s" % (self.priority2,self.source_ip_subnet1))
        self.spsessions[1].execute("route-map map1 %s match matchstr src_ip:%s" % (self.priority2, self.source_ip_subnet2))
        if self.destination1 == 'pass-through':
            self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % self.priority2)
            self.spsessions[1].execute("route-map map1 %s set pass-through shaped" % self.priority2)
        elif self.destination1 == 'pass-through-unshaped':
            self.spsessions[0].execute("route-map map1 %s set pass-through unshaped" % self.priority2)
            self.spsessions[1].execute("route-map map1 %s set pass-through unshaped" % self.priority2)
        elif self.destination1 == 'drop':
            self.spsessions[0].execute("route-map map1 %s set drop" % self.priority2)
            self.spsessions[1].execute("route-map map1 %s set drop" % self.priority2)

    def configRoutePolicies(self, protocol,destination,priority):
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        self.step.genInfo('Add a rule with protocol: %s, destination: %s, priority: %s' % (protocol,destination,priority))
        self.spsessions[0].execute("route-map map1 %s match protocol %s any any" % (priority,protocol))
        self.spsessions[1].execute("route-map map1 %s match protocol %s any any" % (priority, protocol))
        if destination == 'pass-through':
            self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % priority)
            self.spsessions[1].execute("route-map map1 %s set pass-through shaped" % priority)
        elif destination == 'pass-through-unshaped':
            self.spsessions[0].execute("route-map map1 %s set pass-through unshaped" % priority)
            self.spsessions[1].execute("route-map map1 %s set pass-through unshaped" % priority)
        elif destination == 'drop':
            self.spsessions[0].execute("route-map map1 %s set drop" % priority)
            self.spsessions[1].execute("route-map map1 %s set drop" % priority)
        elif destination == 'auto-optimize':
            self.spsessions[0].execute("route-map map1 %s set auto-optimize if-down pass-through" % priority)
            self.spsessions[1].execute("route-map map1 %s set auto-optimize if-down pass-through" % priority)

    def verifyFlowsReclassficationWorks(self, flowID, loop=10):
        periodValue=int(self.periodValue)
        self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        time.sleep(periodValue)
        interval = periodValue / loop
        flag = False
        self.step.genInfo('interval: %s' % interval)
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val= self.port[0])['General']
            self.step.genInfo('Excepted priority: %s. Actual priority: %s' %(self.priority2,details['Route']['Priority in Map']))
            if self.priority2 == details['Route']['Priority in Map']:
                flag=True
                break
            self.step.genInfo('waiting for sleep: %ss' % interval)
            time.sleep(interval)
        assert_true(flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def after(self):
        self.step.genStep('Update the source ip/subnet to: %s which doesn\'t match tga\'s eth1 IP,Verify priority will be the first one: %s ' % (self.source_ip_subnet2,self.priority1))
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s" % (self.priority2,self.source_ip_subnet2))
        loop = 10
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val= self.port[0])['General']
            self.step.genInfo('Excepted priority: %s. Actual priority: %s' %(self.priority1,details['Route']['Priority in Map']))
            if self.priority1 == details['Route']['Priority in Map']:
                flag=True
                break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        assert_equal(self.flowID,details['Stats']['Flow ID'])


    def test_FlowReclassificationWorksWithSourceIPSubnetChanged(self):
        """
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a new Route Policy,set the priority to '10',destination to 'pass-through'.
        3. Generate Traffic :TCP
        4. Check the original tunnel is 'pass-through',priority is '10'.
        5. Add a lower priority route policy and set the source IP/subnet which match tga's eth1 ip
        6. Verify the flow's route policy priority in map after Flows Reclassfication is: '5' in 60 seconds
        7. Update the source IP/subnet which doesn't match tga's eth1 ip
        8. Verify the flow's route policy priority after Flows Reclassification is the first priority: '10' in 60 seconds
        """
        self.systemVxoaAutoFlowReclassificationTemp()
