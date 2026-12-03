import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.netflowtab,
    pytest.mark.test_netflowtab_edit_validation
]
class TestNetFlowTabEditValidation(unittest.TestCase):
    """
    Validations for NetFlow tab Edit dialog
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.app = ApMgmGlobals.getAppliance()
        self.app_name = self.app['mgmt_addr'] + ' ' + '(' + self.app['name'].upper() + ')'
        self.tree.select(self.app_name)
        self.menu = Menu()
        self.report = NetFlowTab()
        self.report.vel = self.report.be.el['vxoa_admin_netflow']
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_NetFlowTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)
        
        self.msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
        
        enable = self.report.be.checkbox(ui_name=self.report.vel['checkbox def_flow_exp_en'], ignore_hidden=True, section=self.edit_section)
        timeout = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_active_flow_timeout'], ignore_hidden=True, section=self.edit_section)
        ob_wan = self.report.be.checkbox(ui_name=self.report.vel['checkbox wan_tx'], num=1, ignore_hidden=True, section=self.edit_section)
        ib_wan = self.report.be.checkbox(ui_name=self.report.vel['checkbox wan_rx'], num=2, ignore_hidden=True, section=self.edit_section)
        ib_lan = self.report.be.checkbox(ui_name=self.report.vel['checkbox lan_tx'], num=3, ignore_hidden=True, section=self.edit_section)
        ob_lan = self.report.be.checkbox(ui_name=self.report.vel['checkbox lan_rx'], num=4, ignore_hidden=True, section=self.edit_section)
        add = self.report.be.button(ui_name=self.report.vel['button def_add'], ignore_hidden=True, section=self.edit_section)
        
        self.step.genStep("Enable %s." % self.report.vel['checkbox def_flow_exp_en'])
        enable.set(True)
        time.sleep(2)
        
        self.step.genStep("Set invalid values to %s." % self.report.vel['inputbox def_active_flow_timeout'])
        invalid_vals = ["", 0, 31, genRandomChar(length=2)]
        for val in invalid_vals:
            timeout.set(val)
            self.__verify(self.report.vel['text invalid_timeout'])
        timeout.set(random.randint(1, 30))
            
        self.step.genStep("Unselect all traffic types.")
        ob_wan.set(False)
        ib_wan.set(False)
        ib_lan.set(False)
        ob_lan.set(False)
        self.__verify(self.report.vel['text invalid_traffic_type'])
        ob_wan.set(True)
        
        self.step.genStep("Set duplicated ip/port to Collectors.")
        ip = genIpAddr()[0]
        port = random.randint(1,65535)
        add.click()
        self.report.vtb.set(value=[None, ip, port])
        add.click()
        self.report.vtb.set(value=[None, ip, port])
        self.__verify(self.report.vel['text dup_ip_port'])
        self.report.vtb.delete()
        
        self.step.genStep("Set invalid ips to Collectors.")
        add.click()
        invalid_vals = {self.report.vel['text invalid_ip']:['\ue003', "%s.%s" % (random.randint(0,256), random.randint(0,256))],
                        self.report.vel['text loopback_ip']:[(lab_credentials.get('ip_2727'))],
                        self.report.vel['text multicast_ip']:[(lab_credentials.get('ip_3155')), (lab_credentials.get('ip_3140')), (lab_credentials.get('ip_3149'))]}
        for err, ips in list(invalid_vals.items()):
            for invalid_ip in ips:
                self.report.vtb.set(value=[None, invalid_ip, port])
                self.__verify(err)
        
        self.step.genStep("Set invalid ports to Collectors.")
        err = self.report.vel['text invalid_port']
        ports = ['\ue003', genRandomChar(length=1), random.choice(list(range(-65535, 1)) + list(range(65536, 99999)))]
        for invalid_port in ports:
            self.report.vtb.set(value=[None, ip, invalid_port])
            self.__verify(err)
    
    def __verify(self, error):
        self.step.genStep("Verify error '%s' is displayed." % error)
        self.report.be.wait(10).until(self.report.be.ec.visibility_of_element_located(self.msg_bar.xpath))
        assert_equal(self.msg_bar.text, error)
    
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
