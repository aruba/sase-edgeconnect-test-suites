import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.TestCurrentFlowsFilterProtocol,
    pytest.mark.skip()
]
class TestCurrentFlowsFilterProtocol(unittest.TestCase):
    """
    Verify the filter Protocol works correctly.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.currflows = CurrentFlows()
    
    def test_CurrentFlowsFilterProtocol(self):
        udp_port = ['53']
        tcp_port = ['21']
        tgs_info = createAllTgInfos()
        self.tga = tgs_info[0]
        self.tgb = tgs_info[1]

        self.step.genInfo("Check if flows table is empty")
        #have to sleep more than 30s due to the icmp or udp timing issue
        assert_true(self.currflows.verifyCurrFlowsCount())
        self.currflows.setCustomize({self.currflows.el['table protocol']:True})
        
        self.step.genStep("Generate three flows: ICMP, TCP and UDP.")
        sendTrafficsOnPortsByIperf(self.tga, self.tgb, tcp_port)
        sendTrafficsOnPortsByIperf(self.tga, self.tgb, udp_port, protocol='udp')
        pinging(self.tga, self.tgb)

        self.step.genStep("Verify three flows are shown")
        assert_true(self.currflows.verifyCurrFlowsCount(3, 2, 3))

        protocols = ['udp', 'tcp', 'icmp']
        for item in protocols:
            self.step.genStep('Select %s from filter Protocol, click "Refresh" button to refresh the table.' % item) 
            self.currflows.be.select(ui_name=self.currflows.el['select def_protocol']).set(item)
            if item == 'tcp':
                self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_port2']).set('21')
            self.currflows.be.icon(attr=self.currflows.el['icon refresh_btn'],ignore_hidden=True).click(2)
            assert_equal(self.currflows.be.icon(attr=self.currflows.el['icon refresh_btn'],ignore_hidden=True).text, self.currflows.el['button def_refresh'])
            self.step.genStep("Verify only %s flow is shown." % item)
            flow_table = self.currflows.tb.data(columns=[self.currflows.el['table protocol']])
            assert_equal(len(flow_table), 1)
            assert_equal(flow_table[0][0], item)
            if item == 'tcp':
                self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_port2']).set('')
            
    def tearDown(self):
        try:
            Logout().logout()
            self.step.genStep("Stop all the flows and close the ssh session.")
            pingAbort(self.tga)
            abortSendTrafficsByIperf(self.tga, self.tgb)
            clearAllTgInfos([self.tga, self.tgb])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
