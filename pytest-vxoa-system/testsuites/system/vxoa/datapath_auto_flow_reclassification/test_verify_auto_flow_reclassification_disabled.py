import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.systemtest_vxoa_flowreclassify_min_reg,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_verify_auto_flow_reclassification_disabled
]
class TestVerifyAutoFlowReclassificationDisabled(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28013: If we set flow re-classify period to 0 sec, auto flow re-classify would be disabled.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.periodValue = self.drive_data['periodValue'][2]

    def before(self):
        self.configFlowReclassificationPeriod(self.periodValue)

    def verifyFlowsReclassficationWorks(self,flowID, loop=10):
        periodValue=int(self.periodValue)
        self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        time.sleep(periodValue)
        interval = 10
        reclassified_flag = False
        self.step.genInfo('interval: %s' % interval)
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val= self.port[0])['General']
            if "Passthrough" in details['Route']['Tx Action'] or "pass-through" in details['Route']['Tx Action']:
                reclassified_flag=False
                break
            else :
                reclassified_flag = True
            self.step.genInfo('Excepted destination: %s. Actual destination: %s.' % (self.tunnel1, details['Route']['Tx Action']))
            self.step.genInfo('waiting for sleep: %ss and recheck the result.' % interval)
            time.sleep(interval)
        assert_false(reclassified_flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def configRoutePolicies(self, protocol,destination,priority):
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        self.step.genInfo('Add a rule with protocol: %s, destination: %s, priority: %s' % (protocol,destination,priority))
        self.spsessions[0].execute("route-map map1 %s match protocol %s any any" % (priority,protocol))
        self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % priority)

        self.spsessions[1].execute("route-map map1 %s match protocol %s any any" % (priority,protocol))
        self.spsessions[1].execute("route-map map1 %s set pass-through shaped" % priority)


    def updateRoutePolicies(self):
        self.spsessions[0].execute("route-map map1 %s set drop" % self.priority1)
        self.spsessions[1].execute("route-map map1 %s set drop" % self.priority1)

    def test_VerifyAutoFlowReclassificationDisabled(self):
        """
        1. Enable and set flow re-classify period to 0 seconds on Orchestrator.
        2. Add a new Route Policy,set the destination to 'pass-through'.
        3. Generate Traffic
        4. Check the original tunnel is 'pass-through'.
        5. update the route policy,set the destination to 'drop'.
        6. Verify the tunnel is still 'pass-through' as auto flows reclassification is disabled .
        """
        self.systemVxoaAutoFlowReclassificationTemp()

    def tearDown_Case(self):
        self.step.genStep('Set flow re-classify period to default value %s on Orchestrator:' % self.drive_data['defaultPeriod'][0])
        self.configFlowReclassificationPeriod(self.drive_data['defaultPeriod'][0])
        self.configFlowReclassificationPeriod(self.drive_data['defaultPeriod'][0],False)
