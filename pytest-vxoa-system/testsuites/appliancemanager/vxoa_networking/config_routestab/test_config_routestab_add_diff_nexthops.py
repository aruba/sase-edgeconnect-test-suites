import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.config_routestab,
    pytest.mark.test_config_routestab_add_diff_nexthops
]
class TestConfigRoutesTabAddDiffNexthops(unittest.TestCase):
    """
    Vxoa-41781: Add same route with different nexthops (add at least 3 Routes)
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_config_routestab_add_diff_nexthops(self):
        self.page = ConfRoutesTab()
        self.step.genStep("add a route")
        asn = random.randint(1,100)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_metric']).set(asn)
        self.step.genStep("click route and add a new route")
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_add_route']).click(4)
        self.cmd1 = "%s.%s.%s.0/24" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        self.mgmt_nexthop = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.nexthop = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.th_nexthop = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(self.cmd1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_next_hop'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath,num=2).set(self.mgmt_nexthop)
        self.page.be.button(ui_name=self.page.el['button p_add'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).click(1)
        
        time.sleep(3)
        self.step.genStep("click route and add the same route with different nexthop")
        self.page.be.button(ui_name=self.page.el['button def_add_route']).click(3)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(self.cmd1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_next_hop'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath,num=2).set(self.nexthop)
        self.page.be.button(ui_name=self.page.el['button p_add'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).click(1)
        
        time.sleep(5)
        self.step.genStep("the third time to click route and add the same route with different nexthop")
        self.page.be.button(ui_name=self.page.el['button def_add_route']).click(4)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(self.cmd1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_next_hop'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath,num=2).set(self.th_nexthop)
        self.page.be.button(ui_name=self.page.el['button p_add'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).click(1)
        
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)
        self.page.be.button(ui_name=self.page.el['button refresh']).click(5)
        whole_apply = self.page.tb.data(columns=[self.page.el['table edit'],self.page.el['table type'],self.page.el['table metric'],""],included=False)
        rest_apply_data =  self.page.parseRoutesTbRest(applianceGet(RestURL.SUBNETS3_ALL,other_app = 'no'))
        self.step.genInfo("Ui data:%s, rest data:%s" %(whole_apply,rest_apply_data))
        assert_true(assertRecordsEqual(whole_apply,rest_apply_data))
        
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set(self.cmd1)
        advert_data = self.page.tb.data(columns=[self.page.el['table adver_peers']],included=True)
        self.step.genInfo("Ui data:%s" % advert_data)
        assert_equal([[""],[""],[""]],advert_data)
        
        self.step.genStep("modify one of the routes,change the advert")
        self.page.be.button(ui_name=self.page.el['button def_all']).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set(self.mgmt_nexthop)
        self.page.tb.select(row=1,column=self.page.el['table edit'],click=10)
        self.page.be.checkbox(ui_name=self.page.el['checkbox p_adver_silver'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(True)
        self.page.be.button(ui_name=self.page.el['button update'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).click(1)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)
        
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set(self.cmd1)
        self.page.be.button(ui_name=self.page.el['button refresh']).click(5)
        update_data = self.page.tb.data(columns=[self.page.el['table adver_peers']],included=True)
        assert_equal([['Ecorg'],['Ecorg'],['Ecorg']],update_data)
        assert_true([""] not in update_data)
        
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set(""+'\ue007')
        tb_data = self.page.tb.data(columns=[self.page.el['table edit'],self.page.el['table type'],self.page.el['table metric'],""],included=False)
        rest_data = self.page.parseRoutesTbRest(applianceGet(RestURL.SUBNETS3_ALL,other_app = 'no'))
        self.step.genInfo("Ui data:%s, rest data:%s" %(tb_data,rest_data))
        assert_true(assertRecordsEqual(tb_data,rest_data))

    def tearDown(self):
        try:
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
        
