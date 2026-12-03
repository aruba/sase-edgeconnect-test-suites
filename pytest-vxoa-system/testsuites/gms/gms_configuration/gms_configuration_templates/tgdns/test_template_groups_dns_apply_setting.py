import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgdns,
    pytest.mark.test_template_groups_dns_apply_setting,
    pytest.mark.sanity_test
]
class TestTemplateGroupsDnsApplySetting(unittest.TestCase):
    """
    Verify function of applying template group settings to appliances--DNS.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tg_el = self.tg.be.el['gms_templates']
        self.el = self.tg.be.el['gms_templates_dns']
        self.groupname = genRandomChar("alphabet", 8)
        self.tg.addTempGroup(self.groupname)
        self.tg.switchTemplate(self.tg_el['link tn_dns'])
        
    def test_templateGroupsDnsApplySetting(self):
        self.step.genStep("Fill valid ip addresses to every DNS field.")
        expect_data = {}
        for field in list(self.tg.be.dict_filter(self.el,['inputbox ns_']).values()):
            expect_data[field] = genIpAddr()[0]
        self.step.genInfo("Add DNS servers: %s" % expect_data)
        for key,val in list(expect_data.items()):
            self.tg.be.inputbox(ui_name=key,axes='following-sibling').set(val)

        expect_data['domainname'] = []
        for i in range(6):
            expect_data['domainname'].append(genRandomChar('alphabet',8))
            self.step.genInfo("Add domain names: %s" % expect_data['domainname'][-1])
            self.tg.be.button(ui_name=self.el['button add']).click()
            self.tg.be.inputbox(ui_name=self.el['inputbox domain_name']).set(expect_data['domainname'][-1])
        self.tg.be.button(ui_name=self.tg_el['button save'],section=self.tg.be.icon(attr=self.tg_el['icon temp_control_panel'],comment='Template control panel').loc).click(2)
        
        self.step.genStep("Select the other appliance of testbed.")
        other_app = ApMgmGlobals.getOtherAppliance()
        self.test_app = other_app['mgmt_addr'] + ' ' + '(' + other_app['name'].upper() + ')'
        DynaTree().select(self.test_app)

        time.sleep(2)
        assert_equal(self.el['text apply_success'], self.tg.applyTemp(self.tg_el['link tn_dns'])[other_app['name'].upper()][self.tg_el['link tn_dns']])
        
        self.step.genStep("Get data that user defined by REST URL")
        actual_data = self.tg.parseDNSRest(applianceGet(RestURL.DNS, 'other_app'))
        for item in list(actual_data.keys()):
            self.step.genInfo("Verify the value of '%s': The expect data is %s, the actual data is %s." % (item, expect_data[item],actual_data[item]))
            assert_true(assertRecordsEqual(expect_data[item],actual_data[item]))
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template group")
            self.tg.delTempGroup()
            self.tg.applyTemp(self.tg_el['link tn_dns'])
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
