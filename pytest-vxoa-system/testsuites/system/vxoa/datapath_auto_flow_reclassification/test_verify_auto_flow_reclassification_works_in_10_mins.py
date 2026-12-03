import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_verify_auto_flow_reclassification_works_in_10_mins
]
class TestVerifyAutoFlowReclassificationWorksIn10mins(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-27659: Change flow re-classify period to 10 minutes, verify flow re-classification works in 10 minutes
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.periodValue = self.drive_data['periodValue'][1]

    def before(self):
        self.configFlowReclassificationPeriod(self.periodValue)

    def verifyFlowsReclassficationWorks(self,flowID, loop=10):
        periodValue=int(self.periodValue)
        time.sleep(90)
        self.step.genInfo('waiting for sleep: 90s and then check the result')
        interval = periodValue / loop
        flag = False
        self.step.genInfo('interval: %s' % interval)
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val= self.port[0])['General']
            self.step.genInfo('Excepted destination: %s. Actual destination: %s.' % (self.tunnel2, details['Route']['Tx Action']))
            if self.tunnel2== details['Route']['Tx Action']:
               flag=True
               break
            self.step.genInfo('waiting for sleep: %ss' % interval)
            time.sleep(interval)
        assert_true(flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def configRoutePolicies(self, protocol,destination,priority):
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        self.step.genInfo('Add a rule with protocol: %s, destination: %s, priority: %s' % (protocol,destination,priority))
        self.spsessions[0].execute("route-map map1 %s match protocol %s any any" % (priority,protocol))
        self.spsessions[1].execute("route-map map1 %s match protocol %s any any" % (priority, protocol))
        self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % priority)
        self.spsessions[1].execute("route-map map1 %s set pass-through shaped" % priority)

    def updateRoutePolicies(self):
        self.spsessions[0].execute("route-map map1 %s set drop" % self.priority1)
        self.spsessions[1].execute("route-map map1 %s set drop" % self.priority1)

    def test_VerifyAutoFlowReclassificationWorksIn10Mins(self):
        """
        1. Enable and set flow re-classify period to 10 mins on Orchestrator.
        2. Add a new Route Policy,set the destination to 'pass-through'.
        3. Generate Traffic
        4. Check the original tunnel is 'pass-through'.
        5. update the route policy,set the destination to 'drop'.
        6. Verify the tunnel after Flows Reclassification is 'Policy drop' in 600 seconds.
        """
        self.systemVxoaAutoFlowReclassificationTemp()

    def tearDown_Case(self):
        self.step.genInfo('Set flow re-classify period to default value %s on Orchestrator:' % self.drive_data['defaultPeriod'][0])
        self.configFlowReclassificationPeriod(self.drive_data['defaultPeriod'][0])
        self.configFlowReclassificationPeriod(self.drive_data['defaultPeriod'][0],False)
