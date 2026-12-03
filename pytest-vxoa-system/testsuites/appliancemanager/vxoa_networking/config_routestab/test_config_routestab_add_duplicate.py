import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.config_routestab,
    pytest.mark.test_config_routestab_add_duplicate
]
class TestConfigRoutesTabAddDuplidate(unittest.TestCase):
    """
    Vxoa-41784: Verify that user should be able to Apply duplicate Routes but only 1 route should be stored and displayed on UI after Apply
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_config_routestab_add_duplicate(self):
        self.page = ConfRoutesTab()
        self.step.genStep("get the table column")
        self.page.be.button(ui_name=self.page.el['button refresh']).click(5)
        tb_data =self.page.tb.data(columns=[self.page.el['table edit'],self.page.el['table type'],self.page.el['table metric'],""],included=False)
        rest_data = self.page.parseRoutesTbRest(applianceGet(RestURL.SUBNETS3_ALL,other_app = 'no'))
        assert_true(assertRecordsEqual(tb_data,rest_data))
        
        asn = random.randint(1,100)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_metric']).set(asn)
        self.step.genStep("click route and add a new route")
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_add_route']).click(1)
        self.cmd1 = "%s.%s.%s.0/24" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        self.mgmt_nexthop = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(self.cmd1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_next_hop'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath,num=2).set(self.mgmt_nexthop)
        self.page.be.button(ui_name=self.page.el['button p_add'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).click(1)

        self.step.genStep("click route and add the same route")
        self.page.be.button(ui_name=self.page.el['button def_add_route']).click(5)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(self.cmd1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_next_hop'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath,num=2).set(self.mgmt_nexthop)
        self.page.be.button(ui_name=self.page.el['button p_add'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text same_route']).is_displayed())
        self.page.be.icon(attr=self.page.el['icon msg_close']).click(5)
        self.page.be.button(ui_name=self.page.el['button p_close'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).click(1)

        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set(self.cmd1)
        add_same = self.page.tb.data(columns=[self.page.el['table edit'],self.page.el['table type'],""],included=False)
        assert_true(len(add_same) < 2)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set("" +'\ue007')

        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)
        self.page.be.button(ui_name=self.page.el['button refresh']).click(5)
        whole_apply = self.page.tb.data(columns=[self.page.el['table edit'],self.page.el['table type'],self.page.el['table metric'],""],included=False)
        rest_apply_data =  self.page.parseRoutesTbRest(applianceGet(RestURL.SUBNETS3_ALL,other_app = 'no'))
        self.step.genInfo("Ui data:%s, rest data:%s" %(whole_apply,rest_apply_data))
        assert_true(assertRecordsEqual(whole_apply,rest_apply_data))
        
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set(self.cmd1)
        get_specific =  self.page.tb.data(columns=[self.page.el['table edit'],self.page.el['table type'],""],included=False)
        assert_true(len(get_specific) == 1)

    def tearDown(self):
        try:
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
        
    
