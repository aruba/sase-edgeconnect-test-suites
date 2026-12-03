import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.routes,
    pytest.mark.test_conf_routes_add_new_route_mgmt
]
class TestRoutesAddNewRouteMgmt(unittest.TestCase):
    """
    Verify the 'add new route' function works well in the table Management of 'routes' page 
    author: llei
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_routesAddNewRouteMgmt(self):
        self.page = ConfRoutes()
        self.before_ins_data = self.page.mgmt_tb.data(columns='',included=False)
        self.step.genStep('Add one entry in table Management.')
        self.page.be.button(ui_name=self.page.el['button mgmt_add_new_route']).click(1)
        self.mgmt_subnet_ip = "%s.%s.%s.0" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        mgmt_nexthop = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        mgmt_source_ip = "0.0.0.0"
        self.entry_val_orig = {self.page.el['table hdr_mgmt_subnet']: [self.mgmt_subnet_ip,'24'],
                               self.page.el['table hdr_mgmt_nexthop']: mgmt_nexthop,
                               self.page.el['table hdr_mgmt_source_ip']: mgmt_source_ip}
        self.page.mgmt_tb.set(value=self.entry_val_orig)
        
        self.step.genStep('Save settings and refresh page.')
        self.page.be.button(ui_name=self.page.el['button def_apply']).click()
        
        self.step.genStep('Verify message "%s" is displayed.' % self.page.el['text save_successful_msg'])
        msg_bar_xpath = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'], comment="Global Message").xpath
        self.page.be.wait(5).until(self.page.be.ec.text_to_be_present_in_element(msg_bar_xpath, self.page.el['text save_successful_msg']))
        
        self.step.genStep('Verify settings can be saved in WebUI.')
        self.after_ins_data = self.page.mgmt_tb.data(columns='',included=False)
        assert_true(assertInserted(self.before_ins_data,self.after_ins_data,[["%s/24" % self.mgmt_subnet_ip,'1',mgmt_nexthop,'mgmt0','0.0.0.0']]))
        
        self.step.genStep('Verify the UI data is consistent with Rest API.')
        rest_dict = applianceGet(RestURL.NETWORK_ROUTES)
        self.tb_rst = self.page.parseMgtRoutesRest(rest_dict)
        self.ui_rep = self.page.mgmt_tb.data(columns='',included=False)
        self.step.genInfo('VXOA UI data: %s, Rest data: %s.' % (self.ui_rep, self.tb_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.tb_rst))
        
    def tearDown(self):
        try:
            self.page.mgmt_tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(3)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

