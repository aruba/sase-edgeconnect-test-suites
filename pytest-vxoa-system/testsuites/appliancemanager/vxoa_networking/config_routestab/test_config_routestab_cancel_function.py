import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.config_routestab,
    pytest.mark.test_config_routestab_cancel_function
]
class TestConfigRoutestabcancelfunction(unittest.TestCase):
    """
    Verify the fuction of "cancel" button
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_config_routestab_cancel_function(self):
        self.page = ConfRoutesTab()
        self.step.genStep("get the orginial results of 'metric number'")
        original_status = self.page.be.inputbox(ui_name=self.page.el['inputbox def_metric']).value
        assert_true(self.page.be.button(ui_name=self.page.el['button def_apply']).is_displayed())
        assert_false(self.page.be.button(ui_name=self.page.el['button def_apply']).is_enabled())
        assert_true(self.page.be.button(ui_name=self.page.el['button def_cancel']).is_displayed())
        assert_false(self.page.be.button(ui_name=self.page.el['button def_cancel']).is_enabled())
        
        asn = random.randint(1,100)
        invalid_asn = random.randint(101,200)
        self.step.genStep("set a invalid data in to metic")
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_metric']).set(invalid_asn)
        assert_true(self.page.be.button(ui_name=self.page.el['button def_cancel']).is_enabled())
        assert_false(self.page.be.button(ui_name=self.page.el['button def_apply']).is_enabled())
        self.step.genStep("set a right data into metic")
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_metric']).set(asn)
        assert_true(self.page.be.button(ui_name=self.page.el['button def_cancel']).is_enabled())
        assert_true(self.page.be.button(ui_name=self.page.el['button def_apply']).is_enabled())

        self.page.be.button(ui_name=self.page.el['button def_cancel']).click(5)
        second_data = self.page.be.inputbox(ui_name=self.page.el['inputbox def_metric']).value
        assert_equal(original_status,second_data)
        
        self.step.genStep("get table data")
        original_table = self.page.tb.data(columns="",included=False)
        
        self.page.be.button(ui_name=self.page.el['button def_add_route']).click(1)
        self.cmd1 = "%s.%s.%s.0/24" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        self.mgmt_nexthop = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(self.cmd1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_next_hop'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath,num=2).set(self.mgmt_nexthop)
        self.page.be.button(ui_name=self.page.el['button p_add'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).click(1)
        
        self.page.be.button(ui_name=self.page.el['button def_cancel']).click(5)
        self.step.genStep('Verify settings can not be saved in WebUI.')
        after_ins_data = self.page.tb.data(columns='',included=False)
        assert_true(assertRecordsEqual(original_table, after_ins_data))
        
        self.step.genStep('Verify the UI data is consistent with Rest API.')
        rest_dict_all = applianceGet(RestURL.SUBNETS3_ALL)
        self.tb_rst = self.page.parseRoutesTbRest(rest_dict_all)
        self.ui_rep = self.page.tb.data(columns=[self.page.el['table edit'],self.page.el['table type'],self.page.el['table metric'],""],included=False)
        self.step.genInfo('VXOA UI data: %s, Rest data: %s.' % (self.ui_rep, self.tb_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.tb_rst))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
