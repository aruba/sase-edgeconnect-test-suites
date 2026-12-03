import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.vrrptab,
    pytest.mark.test_vrrptab_edit_validation
]
class TestVRRPTabEditValidation(unittest.TestCase):
    """
    Validations for VRRP tab Edit dialog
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
        self.report = VRRPTab()
        self.report.vel = self.report.be.el['vxoa_conf_vrrp']
        self.common_el = self.report.be.el['common_element']
        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'router'))
        spsession.close()
        spsession2 = ApplianceSession(self.app)
        spsession2.execute("interface wan0 vrrp %s ip %s" % (random.randint(1,100), genIpAddr()[0]))
        spsession2.close()
        time.sleep(10)
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_VRRPTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)
        
        msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
        
        self.step.genStep("Click Add VRRP button")
        self.report.be.button(ui_name=self.report.vel['button add']).click(1)
        msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'], comment='Global Message')
        
        self.step.genStep("Input some invalid values to Group ID")
        for neg in negValue("number", [1,255], False):
            self.step.genInfo("Negative value: %s" % neg)
            self.report.vtb.set(value={self.report.vel['table group_id']: neg})
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, self.report.vel['text invalid_group_id'])
        gid = random.randint(101,255)
        self.report.vtb.set(value={self.report.vel['table group_id']: gid})
        
        self.step.genStep("Input some invalid values to Virtual IP")
        for neg in negValue("number", [0,0], True):
            self.step.genInfo("Negative value: %s" % neg)
            self.report.vtb.set(value={self.report.vel['table virtual_ip']: neg})
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, self.report.vel['text invalid_virtual_ip'])
        vip = genIpAddr()[0]
        self.report.vtb.set(value={self.report.vel['table virtual_ip']: vip})
        
        self.step.genStep("Input some invalid values to Advertisement Timer")
        for neg in negValue("number", [1,255], False):
            self.step.genInfo("Negative value: %s" % neg)
            self.report.vtb.set(value={self.report.vel['table ad_timer']: neg})
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, self.report.vel['text invalid_ad_timer'])
        self.report.vtb.set(value={self.report.vel['table ad_timer']: random.randint(1,255)})
        
        self.step.genStep("Input some invalid values to Priority")
        for neg in negValue("number", [1,254], False):
            self.step.genInfo("Negative value: %s" % neg)
            self.report.vtb.set(value={self.report.vel['table priority']: neg})
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, self.report.vel['text invalid_priority'])
        self.report.vtb.set(value={self.report.vel['table priority']: random.randint(1,254)})
        
        self.step.genStep("Input 9 characters to Authentication String")
        auth_str = genRandomChar('alphabet', 9)
        self.report.vtb.set(value={self.report.vel['table auth_string']: auth_str})
        self.report.be.button(ui_name=self.report.vel['button apply']).click(1)
        self.report.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text invalid_auth_str1'])
        self.report.vtb.set(value={self.report.vel['table auth_string']: genRandomChar('alphabet', 8)})
        
        self.step.genStep("Add two entries with the same group id and interface")
        self.report.be.button(ui_name=self.report.vel['button add']).click(1)
        self.report.vtb.set(value={self.report.vel['table group_id']: gid, self.report.vel['table virtual_ip']: genIpAddr()[0]})
        self.report.be.button(ui_name=self.report.vel['button apply']).click(1)
        self.report.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text err_same_gid_inf'] % (gid, 'wan0'))
        
        self.step.genStep("Add two entries with the same Virtual IP and interface")
        self.report.vtb.set(value={self.report.vel['table group_id']: random.randint(1,100), self.report.vel['table virtual_ip']: vip})
        self.report.be.button(ui_name=self.report.vel['button apply']).click(1)
        self.report.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text err_same_vip_inf'] % (vip, 'wan0'))
        
    def tearDown(self):
        try:
            spsession = ApplianceSession(self.app)
            assert_true(setSystemMode(spsession, 'bridge'))
            spsession.close()
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
