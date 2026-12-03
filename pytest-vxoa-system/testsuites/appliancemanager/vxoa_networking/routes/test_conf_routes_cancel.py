import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.routes,
    pytest.mark.test_conf_routes_cancel
]
class TestRoutesCancel(unittest.TestCase):
    """
    Verify the 'cancel' function works well in the table Management and table Lan of 'routes' page 
    author: llei
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_routesCancel(self):
        self.page = ConfRoutes()
        self.before_ins_data = self.page.mgmt_tb.data(columns='',included=False)
        self.step.genStep('Add one entry in table Management.')
        self.page.be.button(ui_name=self.page.el['button mgmt_add_new_route']).click(1)
        mgmt_subnet_ip = "%s.%s.%s.0" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        mgmt_nexthop = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        mgmt_source_ip = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.entry_val_orig = {self.page.el['table hdr_mgmt_subnet']: [mgmt_subnet_ip,'24'],
                               self.page.el['table hdr_mgmt_nexthop']: mgmt_nexthop,
                               self.page.el['table hdr_mgmt_source_ip']: mgmt_source_ip}
        self.page.mgmt_tb.set(value=self.entry_val_orig)
        
        self.step.genStep('Cancel settings')
        self.page.be.button(ui_name=self.page.el['button def_cancel']).click()
    
        self.step.genStep('Verify settings can not be saved in WebUI.')
        self.after_ins_data = self.page.mgmt_tb.data(columns='',included=False)
        assert_true(assertRecordsEqual(self.before_ins_data, self.after_ins_data))
        
        self.step.genStep('Verify the UI data is consistent with Rest API.')
        rest_dict_mgmt = applianceGet(RestURL.NETWORK_ROUTES)
        self.tb_rst = self.page.parseMgtRoutesRest(rest_dict_mgmt)
        self.ui_rep = self.page.mgmt_tb.data(columns='',included=False)
        self.step.genInfo('VXOA UI data: %s, Rest data: %s.' % (self.ui_rep, self.tb_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.tb_rst))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

