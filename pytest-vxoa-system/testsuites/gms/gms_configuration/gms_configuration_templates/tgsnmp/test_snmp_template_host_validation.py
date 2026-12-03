import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsnmp,
    pytest.mark.TestTGSNMPHostValidation
]
class TestTGSNMPHostValidation(unittest.TestCase):
    """
    Verify the validations for Trap Receivers entry Host field
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg =  TemplateGroups()
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["vxoa_admin_snmp"].items()) + list(self.tg.be.el["gms_main_menu"].items()))
        Menu().open(self.tg.menu_nav[0], self.tg.menu_nav[1])
    
    def __btnStatWithError(self):
        time.sleep(5)
        btn_grp = self.tg.be.icon(attr=self.els['icon tmp_btn_grp']).loc
        assert_true(self.tg.be.button(ui_name=self.els["button add"]).is_enabled())
        assert_false(self.tg.be.button(ui_name=self.els["button save"], section=btn_grp).is_enabled())
        assert_false(self.tg.be.button(ui_name=self.els["button saveas"], section=btn_grp).is_enabled())
        assert_true(self.tg.be.button(ui_name=self.els["button cancel"], section=btn_grp).is_enabled())
    
    def __inputHostAndVerify(self):
        self.step.genStep("Click on Add button")
        self.tg.be.icon(attr=self.els['icon add_section'],ignore_hidden=True).click(1)
        self.step.genStep("Set Host with value '%s'" % self.invalid_host)
        self.trap_rece_tb.set(value={self.els['table tr_host']:genIpAddr(1)[0]})
        self.trap_rece_tb.set(value={self.els['table tr_host']:self.invalid_host})
        
        self.step.genStep("Verify alert '%s' is displayed" % self.alert)
        assert_true(self.tg.be.text(ui_name=self.alert).is_displayed())
        self.__btnStatWithError()
        self.step.genStep("Click on Cancel to restore changes")
        self.tg.be.button(ui_name=self.els["button cancel"]).click(3)
    
    def test_TGSNMPHostValidation(self):
        self.step.genStep("Create a new template group and switch to it")
        self.temp = genRandomChar("alphabet", 8)
        self.tg.addTempGroup(self.temp)
        self.tg.switchTempGroup(self.temp)
        self.tg.switchTemplate(self.els["text snmp"])
        self.tg.selectTemplates([self.els["text snmp"]])
        
        self.snmp_v3_tb = self.tg.tb(table=self.tg.be.icon(attr=self.els['icon v3_table_icon'],ignore_hidden=True).xpath)
        self.trap_rece_tb = self.tg.tb(table=self.tg.be.icon(attr=self.els['icon trap_table_icon'],ignore_hidden=True).xpath)
        
        self.alert = self.els["text alert_invalid_host"]
        self.invalid_host = "%s.%s.%s.%s" % (genRandomChar(None,2), genRandomChar(None,2), genRandomChar(None,2), genRandomChar(None,2))
        self.__inputHostAndVerify()
        
        self.invalid_host = random.randint(0,256)
        self.__inputHostAndVerify()
        
        self.invalid_host = "%s.%s" % (random.randint(0,256), random.randint(0,256))
        self.__inputHostAndVerify()
        
        self.invalid_host = "%s.%s.%s" % (random.randint(1,256), random.randint(0,256), random.randint(0,256))
        self.__inputHostAndVerify()
        
        self.invalid_host = "0.%s.%s.%s" % (random.randint(0,256), random.randint(0,256), random.randint(0,256))
        self.__inputHostAndVerify()
        
        self.invalid_host = "1.1.1.%s" % random.randint(256,300)
        self.__inputHostAndVerify()
        
        self.invalid_host = "1.1.%s.1" % random.randint(256,300)
        self.__inputHostAndVerify()
        
        self.invalid_host = "1.%s.1.1" % random.randint(256,300)
        self.__inputHostAndVerify()
        
        self.invalid_host = "%s.1.1.1" % random.randint(256,300)
        self.__inputHostAndVerify()
        
        self.invalid_host = (lab_credentials.get('ip_0013') + "/")
        self.__inputHostAndVerify()
        
        self.invalid_host = "1.1/1.1"
        self.__inputHostAndVerify()
        
        self.alert = self.els["text alert_loopback_addr"]
        self.invalid_host = "127.%s.%s.%s" % (random.randint(0,255), random.randint(0,255), random.randint(0,255))
        self.__inputHostAndVerify()
        
        self.alert = self.els["text alert_multicast_addr"]
        self.invalid_host = "224.%s.%s.%s" % (random.randint(0,255), random.randint(0,255), random.randint(0,255))
        self.__inputHostAndVerify()
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
