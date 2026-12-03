import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.dnstab,
    pytest.mark.test_dnstab_edit_validation
]
class TestDNSTabEditValidation(unittest.TestCase):
    """
    Validations for DNS tab Edit dialog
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
        self.report = DnsTab()
        self.report.vel = self.report.be.el['vxoa_admin_dns']
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_DNSTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)

        msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
        
        self.step.genStep("Verify the validation of IP fields.")
        ip_fields = self.report.be.dict_filter(self.report.vel,['inputbox def_ns_'])
        neg_values = negValue("number",[0,255],True)
        for val in list(ip_fields.values()):
            target = self.report.be.inputbox(ui_name=val,axes='following-sibling')
            self.step.genInfo("Verify the validation of %s." % val)
            for val in neg_values:
                target.set(val)
                assert_true(msg_bar.is_displayed())
                assert_true(self.report.vel['text invalid_ip_msg'] in msg_bar.text)
            self.report.be.button(ui_name=self.report.vel['button cancel'],section=self.edit_section).click(1)
        
        self.step.genStep("Verify the domain name can not be empty.")
        self.report.be.button(ui_name=self.report.vel['button def_add']).click(1)
        self.report.vtb.set(value=[' '])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text empty_msg'])
        
        self.step.genStep("Verify the validation of %s field." % self.report.vel['table domain_name'])
        domain_name = genRandomChar('alphabet',8)
        self.report.vtb.set(value=['-%s' % (domain_name)])
        time.sleep(1)
        self.report.vtb.select(column=self.report.vel['table domain_name'], click=None)['loc'].find_element_by_tag_name('input').send_keys('a')
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text invalid_domain_name_msg'])

        domain_name = genRandomChar('alphabet',40)
        self.step.genStep("Set a domain name which has 41 chars.")
        self.report.vtb.set(value=[domain_name])
        time.sleep(1)
        self.report.vtb.select(column=self.report.vel['table domain_name'], click=None)['loc'].find_element_by_tag_name('input').send_keys('a')
        assert_true(msg_bar.is_displayed())
        assert_true(self.report.vel['text max_chars_error_msg'] in msg_bar.text)
        self.report.be.button(ui_name=self.report.vel['button cancel'],section=self.edit_section).click(1)
        
        self.step.genStep("Verify the %s can not be duplicated." % self.report.vel['table domain_name'])
        domain_name = 'www.baidu.com'
        for i in range(2):
            self.report.be.button(ui_name=self.report.vel['button def_add']).click(1)
            self.report.vtb.set(value={self.report.vel['table domain_name']:domain_name})
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text dup_name_error_msg'])
    
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
