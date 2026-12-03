import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.config_routestab,
    pytest.mark.test_config_routestab_verify_state
]
class TestConfigRoutesTabVerifyState(unittest.TestCase):
    """
    Vxoa-41778: Verify the State of Route (UP/DOWN)
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_config_routestab_verify_state(self):
        self.page = ConfRoutesTab()
        self.step.genStep("add a route with unreachable nexthop")
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_add_route']).click(1)
        self.cmd1 = "%s.%s.%s.0/24" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        self.mgmt_nexthop = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(self.cmd1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_next_hop'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath,num=2).set(self.mgmt_nexthop)
        self.page.be.button(ui_name=self.page.el['button p_add'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).click(1)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)
        self.page.be.button(ui_name=self.page.el['button refresh']).click(5)

        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set(self.cmd1)
        set_state = self.page.tb.data(columns=[self.page.el['table state']],included=True)
        assert_equal([['DOWN']],set_state)

        self.page.tb.delete()
        self.step.genStep("add a route with reachable nexthop")
        self.page.be.button(ui_name=self.page.el['button def_add_route']).click(5)
        self.cmd2 = "%s.%s.%s.0/24" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        wan0_set = self.tb_para['WANEM_DPIP1']
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(self.cmd2)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_next_hop'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath,num=2).set(wan0_set)
        self.page.be.button(ui_name=self.page.el['button p_add'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).click(1)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)
        self.page.be.button(ui_name=self.page.el['button refresh']).click(5)

        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set(self.cmd2)
        second_state = self.page.tb.data(columns=[self.page.el['table state']],included=True)
        assert_equal([['UP']],second_state)
        
    def tearDown(self):
        try:
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()














