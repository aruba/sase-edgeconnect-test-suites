import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.config_routestab,
    pytest.mark.test_config_routestab_edit_with_nexthop_check
]
class TestConfigRoutesTabEditWithNexthopCheck(unittest.TestCase):
    """
    Vxoa-41777:  Verify that Route with nexthop is updated successfully
                Check the ALL/Learned tabs for target Appliance should have the Route
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_config_routestab_edit_with_nexthop_check(self):
        self.page = ConfRoutesTab()
        app1 = ApMgmGlobals().getAppliance()
        app2 = ApMgmGlobals.getOtherAppliance()
        app1_name = app1['name'].upper()
        metric = random.randint(0,106)
        
        self.page.tb.delete()
        self.page.be.checkbox(ui_name=self.page.el['checkbox def_auto_subnet']).set(True)
        self.page.be.button(ui_name=self.page.el['button def_add_route']).click(1)
        self.cmd1 = "%s.%s.%s.0/24" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        self.mgmt_nexthop = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(self.cmd1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_next_hop'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath,num=2).set(self.mgmt_nexthop)
        self.page.be.button(ui_name=self.page.el['button p_add'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).click(1)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)
        self.page.be.button(ui_name=self.page.el['button refresh']).click(5)

        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set(self.cmd1)
        self.page.tb.select(row=1,column=self.page.el['table edit'],click=10)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_metric'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath,num=3).set(metric)
        self.page.be.checkbox(ui_name=self.page.el['checkbox p_adver_silver'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(True)
        self.page.be.checkbox(ui_name=self.page.el['checkbox p_adver_route'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(True)
        self.page.be.select(ui_name=self.page.el['select p_tag'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(self.drive_data['tag'][1])
        self.page.be.textarea(ui_name=self.page.el['textarea p_comment'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(metric)
        self.page.be.button(ui_name=self.page.el['button update'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).click(1)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)
        self.page.be.button(ui_name=self.page.el['button refresh']).click(5)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set("" +'\ue007')
        self.page.be.button(ui_name=self.page.el['button refresh']).click(5)

        whole_apply = self.page.tb.data(columns=[self.page.el['table edit'],self.page.el['table type'],self.page.el['table metric'],""],included=False)
        rest_apply_data =  self.page.parseRoutesTbRest(applianceGet(RestURL.SUBNETS3_ALL,other_app = 'no'))
        self.step.genInfo("Ui data:%s, rest data:%s" %(whole_apply,rest_apply_data))
        assert_true(assertRecordsEqual(whole_apply,rest_apply_data))
        
        self.step.genStep("switch to appliance b and check the column")
        self.app1_win = Sel().getCurrentWindow()
        self.app2_win = Sel().openNewWindow()
        Sel().switchWindow(self.app2_win)
        assert_true(Login(app2).login())
        self.page2 = ConfRoutesTab()
        self.page2.be.button(ui_name=self.page2.el['button refresh']).click(5)
        cmd_data = self.page2.tb.data(columns=[self.page2.el['table subnet']],included=True)
        assert_true([self.cmd1] not in cmd_data)

    def tearDown(self):
        try:
            Sel().switchWindow(self.app1_win)
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
            Logout().logout()
            Sel().switchWindow(self.app2_win)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

        
        
