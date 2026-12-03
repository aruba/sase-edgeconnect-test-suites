import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.test_aa_vxoa_networking2_setup
]
class TestVXOANetworking2Setup(unittest.TestCase):
    """
    Setup environment for VXOA Networking2 (Router mode)
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        postGmsRestSession(GmsRestURL.ZONES, {})
        time.sleep(90)
        assert_true(Login().login())
        
    def test_aa_vxoa_networking2_setup(self):
        self.step.genStep("Configure the Router mode")
        self.dep = ConfDeployment()
        self.old_rest_dict = applianceGet(RestURL.DEPLOYMENT)
        self.old_rest = self.dep.parseBridgeRest(self.old_rest_dict)
        self.dep.be.button(ui_name=self.dep.el['button def_router'], section=self.dep.be.icon(attr=self.dep.el['icon page_content']).xpath).click()
        lanif1 = 'lan0'
        ipmask1 = "%s.%s.%s.10/24" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        nh1 = ''
        vlan1 = ''
        lanlb1 = 'None'
        wanif2= 'wan0'
        ipmask2 = self.old_rest[0][0][2]
        nh2 = self.old_rest[0][0][8]
        vlan2 = ''
        wanlb2 = 'None'
        fw2 = 'Allow All'
        nat2 = False
        self.new_conf = [[[lanif1,ipmask1,vlan1,nh1,lanlb1]],[[wanif2,ipmask2,vlan2,nh2,wanlb2,fw2,nat2]]]
        self.dep.configRouterInterfaces(self.new_conf)
        self.dep.configIfShaper([['4000', '4000']])
        self.dep.be.button(ui_name=self.dep.el['button def_apply']).click(2)
        self.step.genStep("Click confirm button and wait")
        self.dep.waitWaitingDialogInvisiable(60)
        self.dep.be.button(ui_name=self.dep.el['button confirm_dialog_ok'], section=self.dep.el['section confirm_dialog']).click(3)
        self.dep.waitForReboot()
    
    def tearDown(self):
        Sel().quit()
