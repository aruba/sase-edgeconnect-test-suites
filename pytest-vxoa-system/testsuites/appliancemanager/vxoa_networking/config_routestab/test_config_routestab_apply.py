import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.config_routestab,
    pytest.mark.test_config_routestab_apply
]
class TestConfigRoutesTabApply(unittest.TestCase):
    """
    Verify the apply of 'Configuration - bgp' page.
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_ConfigRoutesTabApply(self):
        self.page = ConfRoutesTab()
        asn = random.randint(1,100)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_metric']).set(asn)
        self.step.genStep("click route and add a new route")
        self.page.be.button(ui_name=self.page.el['button def_add_route']).click(1)
        self.cmd1 = "%s.%s.%s.0/24" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        self.mgmt_nexthop = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(self.cmd1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_next_hop'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath,num=2).set(self.mgmt_nexthop)
        self.page.be.button(ui_name=self.page.el['button p_add'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).click(1)

        self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text apply']).is_displayed())
        self.page.be.button(ui_name=self.page.el['button refresh']).click(5)
        self.step.genStep('Verify the UI data is consistent with Rest API.')
        rest_dict_all = applianceGet(RestURL.SUBNETS3_ALL)
        self.tb_rst = self.page.parseRoutesTbRest(rest_dict_all)
        self.ui_rep = self.page.tb.data(columns=[self.page.el['table edit'],self.page.el['table type'],self.page.el['table metric'],""],included=False)
        self.step.genInfo('VXOA UI data: %s, Rest data: %s.' % (self.ui_rep, self.tb_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.tb_rst))
        
    def tearDown(self):
        try:
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

