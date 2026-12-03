import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.TestFlowsFilterProtocol
]
class TestFlowsFilterProtocol(unittest.TestCase):
    """
    Verify the function filtering Protocol  in 'Flows' tab works correctly in GMS.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_FlowsFilterProtocol(self):
        self.step.genStep("Select the Alarm tab from view menu.")
        flowstab = FlowsTab()
        menu = Menu()
        menu.open(flowstab.menu_nav[0], flowstab.menu_nav[1])
        
        self.step.genStep("Select the current appliance of testbed.")
        current_app = ApMgmGlobals.getAppliance()
        current_app_node_name = test_app = current_app['mgmt_addr'] + ' ' + '(' + current_app['name'].upper() + ')'
        DynaTree().select(test_app)
        
        self.step.genInfo("Check if flows table is empty")
        assert_true(flowstab.verifyCurrFlowsCount())
        
        self.step.genStep("Generate three flows: ICMP, TCP and UDP.")
        udp_port = ['53']
        tcp_port = ['21']
        tgs_info = createAllTgInfos()
        self.tga = tgs_info[0]
        self.tgb = tgs_info[1]
        sendTrafficsOnPortsByIperf(self.tga, self.tgb, tcp_port)
        sendTrafficsOnPortsByIperf(self.tga, self.tgb, udp_port, protocol='udp')
        pinging(self.tga, self.tgb)
        
        self.step.genStep("Verify three flows are shown")
        assert_true(flowstab.verifyCurrFlowsCount(10, 5, 3))

        self.step.genStep('toggle on Protocal from Customize')
        flowstab.setCustomize({flowstab.el['checkbox customize_protocol']:True})

        protocols = ['udp', 'tcp', 'icmp']
        sel_pro = flowstab.be.select(ui_name=flowstab.el['select def_protocol'])
        for item in protocols:
            self.step.genStep('Select %s from filter Protocol, click "Apply" button to refresh the table.' % item) 
            sel_pro.set(item)
            flowstab.be.button(ui_name=flowstab.el['button apply']).click(1.5)

            self.step.genStep("Verify only %s flow is shown." % item)
            flow_table = flowstab.data(columns=[flowstab.el['checkbox customize_protocol'],flowstab.el['table ip1'],flowstab.el['table ip2']])
            assert_equal(len(flow_table), 1)
            assert_equal(flow_table[0][0], item)
        
    def tearDown(self):
        try:
            self.step.genStep("Stop all the flows and close the ssh session.")
            pingAbort(self.tga)
            abortSendTrafficsByIperf(self.tga, self.tgb)
            clearAllTgInfos([self.tga, self.tgb])
            restoreFlowsFilters()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
