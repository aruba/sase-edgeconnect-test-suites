import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.routes,
    pytest.mark.test_conf_routes_validation
]
class TestRoutesValidation(unittest.TestCase):
    """
    Verify validation for 'Subnet' and 'Next-host IP' and 'Metric' in the 'routes' page 
    author: llei
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfRoutes()
        self.msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'], comment='Global Message')
    
    def __validation_mgmt(self, mgmtEntry, entryValues, message):
        self.page.be.button(ui_name=self.page.el['button mgmt_add_new_route']).click(1)
        self.entry_val_orig = {mgmtEntry: entryValues}
        self.page.mgmt_tb.set(value=self.entry_val_orig)
        assert_true(self.msg_bar.is_displayed())
        assert_equal(self.msg_bar.text, message)
        self.page.be.button(ui_name=self.page.el['button def_cancel']).click()
    
    def test_routesValidation(self):
        prefix1 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        ip1 = "%s.10" % prefix1
        ip2 = "%s.20" % prefix1
        ip3 = "%s.0" % prefix1
        ip4 = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        str_1 = str(random.randint(33,4094)) 
        metricStr = str(random.randint(256,4094))
        nh1 = "%s.1" % prefix1
        invalichar1 =  genRandomChar(str_type = "alphabet",length=10)
        invalichar2 =  genRandomChar(str_type = "spec_char",length=10)
        
        self.step.genStep("Input some invalid values to Subnet in table Mangement")
        mgmtEntry = self.page.el['table hdr_mgmt_subnet']
        entryValues = [ip1,'24']
        message = self.page.el['text invalid_subnet_msg']
        self.__validation_mgmt(mgmtEntry, entryValues, message)
        entryValues = [invalichar1,'24']
        message = self.page.el['text invalid_subnet_msg_1']
        self.__validation_mgmt(mgmtEntry, entryValues, message)
        entryValues = [invalichar2,'24']
        message = self.page.el['text invalid_subnet_msg_1']
        self.__validation_mgmt(mgmtEntry, entryValues, message)
        entryValues = [ip3,str_1]
        message = self.page.el['text invalid_subnet_msg_2'] % str_1
        self.__validation_mgmt(mgmtEntry, entryValues, message)
        
        self.step.genStep("Input some invalid values to Next-hop IP in table Mangement")
        mgmtEntry = self.page.el['table hdr_mgmt_nexthop']
        entryValues = invalichar1
        message = self.page.el['text invalid_subnet_msg_1']
        self.__validation_mgmt(mgmtEntry, entryValues, message)
        entryValues = invalichar2
        message = self.page.el['text invalid_subnet_msg_1']
        self.__validation_mgmt(mgmtEntry, entryValues, message)

        self.step.genStep("Input some invalid values to source IP in table Mangement")
        mgmtEntry = self.page.el['table hdr_mgmt_source_ip']
        entryValues = invalichar1
        message = self.page.el['text invalid_subnet_msg_1']
        self.__validation_mgmt(mgmtEntry, entryValues, message)
        entryValues = invalichar2
        message = self.page.el['text invalid_subnet_msg_1']
        self.__validation_mgmt(mgmtEntry, entryValues, message)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

