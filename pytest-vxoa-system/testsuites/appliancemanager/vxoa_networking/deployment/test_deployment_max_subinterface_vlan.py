import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking,
    pytest.mark.deployment,
    pytest.mark.test_deployment_max_subinterface_vlan,
    pytest.mark.skip()
]
class TestDeploymentMaxSubinterfaceVlan(unittest.TestCase):
    """
    sel-163: Verify max Sub-Interfaces/VLANs can be configured
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def __configAndVerify(self, num, vlan, msg):
        new_config = [self.old_config[0][0]]
        i = 1
        while i <= num:
            prefix = "%s.%s.%s" % (i,random.randint(0,255),random.randint(0,255))
            ip = "%s.10/24" % prefix
            vlan = str(i * 10) if vlan else ''
            nh = "%s.1" % prefix
            new_config.append(['lan0','None',ip,vlan,'None','Allow All',False,'wan0',nh])
            i += 1
        self.dep.configBridgeInterfaces([new_config])
        self.dep.configIfShaper([self.old_rest['sysConfig']['maxBW']/i for x in range(i)])
        self.dep.be.button(ui_name=self.dep.el['button def_apply']).click(1)
        self.step.genStep("Verify message '%s' is displayed" % msg)
        msg_bar = self.dep.be.icon(attr=self.dep.be.el['common_element']['icon global_msg'])
        self.dep.be.wait(300).until(self.dep.be.ec.visibility_of_element_located(msg_bar.xpath))
        assert_equal(msg_bar.text, msg)
        self.dep.waitWaitingDialogInvisiable(300)
        self.step.genStep("Verify REST API")
        rest_config = self.dep.parseBridgeRest(applianceGet(RestURL.DEPLOYMENT))
        expect_config = self.old_config if num > 20 else [new_config]
        assert_true(assertRecordsEqual(rest_config[0], expect_config[0]))
        
    def test_DeploymentMaxSubinterfaceVlan(self):
        self.dep = ConfDeployment()
        self.step.genStep("Get original configuration from rest")
        self.old_rest = applianceGet(RestURL.DEPLOYMENT)
        self.old_config = self.dep.parseBridgeRest(self.old_rest)
        self.step.genStep("Add 21 sub-interfaces and apply")
        self.__configAndVerify(21, False, self.dep.el['text invalid_max_ip_msg'])
        self.step.genStep("Add 21 vlan and apply")
        self.__configAndVerify(21, True, self.dep.el['text invalid_max_vlan_msg'])
        self.step.genStep("Add 20 sub-interfaces and apply")
        self.__configAndVerify(20, False, self.dep.el['text apply_msg'])
        self.step.genStep("Add 20 vlan and apply")
        self.__configAndVerify(20, True, self.dep.el['text apply_msg'])
        
    def tearDown(self):
        try:
            self.dep.configBridgeInterfaces(self.old_config)
            self.dep.configIfShaper([self.old_rest['sysConfig']['maxBW']])
            self.dep.be.button(ui_name=self.dep.el['button def_apply']).click(1)
            self.dep.waitWaitingDialogInvisiable(60)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
