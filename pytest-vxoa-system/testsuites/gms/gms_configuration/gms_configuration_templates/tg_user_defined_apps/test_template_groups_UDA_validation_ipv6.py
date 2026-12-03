import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_user_defined_apps,
    pytest.mark.TestTemplateGroupsUDAValidationIpv6
]
class TestTemplateGroupsUDAValidationIpv6(unittest.TestCase):
    """
    Verify IPv6 validation in Source IP/Subnet and Dest IP/Subnet -- Templates - UDA
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = TemplateGroups()
        self.temp = self.page.el['link tn_uda']
        self.temp_el = self.page.be.el['gms_templates_uda']
        self.src = self.temp_el['table source_ip']
        self.dest = self.temp_el['table dest_ip']
        menu = Menu()
        menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
        self.step.genStep("create a new template group")
        self.tgname = genRandomChar('alphabet', 8)
        self.page.addTempGroup(self.tgname)
        self.step.genStep("Switch to '%s' template." % self.temp)
        self.page.switchTemplate(self.temp)
        
    def test_templateGroupsUDAValidationIpv6(self):
        self.step.genStep('Add a new entry.')
        self.page.be.button(ui_name='Add Rule').click(1)

        neg_ipv6_addr = [[('2002:::'), self.temp_el["text ipv6_colon"]],
                            ['2002:', self.temp_el["text ipv6_few_part"]],
                            ['20022::', self.temp_el["text ipv6_invalid_hex"]]]
        for field in [self.src, self.dest]:
            for val, msg in neg_ipv6_addr:
                self.step.genStep("Input '{}' in {} IP field.".format(val, field))
                self.page.tb.select(column=field)
                self.page.be.textarea(comment=field).set("%s/128" % val)
                self.step.genInfo("Verify error message '{}' is displayed.".format(msg))
                assert_true(self.page.be.text(ui_name=msg).is_displayed())
                self.page.be.button(ui_name=self.page.be.el['common_element']['button textarea_close']).click(1)
            
            neg_masks = negValue("number",[0,128])
            for mask in neg_masks:
                self.step.genStep("Input '%s' in %s mask field." % (mask, field))
                self.page.tb.select(column=field)
                self.page.be.textarea(comment=field).set(('::/%s') % ('' if mask=='\ue003' else mask))
                if mask == '\ue003':
                    msg = self.temp_el["text ipv6_mask_empty"]
                elif isinstance(mask, int):
                    msg = self.temp_el["text ipv6_mask_range"]
                else:
                    msg = self.temp_el["text ipv6_mask_char"]
                self.step.genInfo("Verify error message '{}' is displayed.".format(msg))
                assert_true(self.page.be.text(ui_name=msg).is_displayed())
                self.page.be.button(ui_name=self.page.be.el['common_element']['button textarea_close']).click(1)
        
        neg_vals = [['any', (lab_credentials.get('ip_0012') + '/24')],
                    [(lab_credentials.get('ip_0012') + '/24'), 'any'],
                    [(lab_credentials.get('ip6_0171') + '/64'), 'any'],
                    ['any', (lab_credentials.get('ip6_0171') + '/64')],
                    [(lab_credentials.get('ip_0012') + '/24'), (lab_credentials.get('ip6_0171') + '/64')],
                    [(lab_credentials.get('ip6_0171') + '/64'), (lab_credentials.get('ip_0012') + '/24')]]
        for src, dest in neg_vals:
            self.step.genStep("Set %s as '%s', and set %s as '%s'." % (self.src, src, self.dest, dest))
            self.page.tb.set(value={self.src: src, self.dest: dest})
            self.page.be.button(ui_name=self.page.el['button save']).click(1)
            self.step.genInfo("Verify error message '{}' is displayed.".format(self.temp_el['text src_dest_not_match'].format('1000')))
            assert_true(self.page.be.text(ui_name=self.temp_el['text src_dest_not_match'].format('1000')).is_displayed())
            #self.page.be.icon(attr=self.page.be.el['common_element']['icon delete_icon'],
            #                    section=self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg']).xpath).click(1)
            self.page.be.button(ui_name=self.page.el['button cancel'], section=self.page.be.icon(attr=self.page.el['icon temp_control_panel']).xpath).click(3)
            self.page.be.button(ui_name='Add Rule').click(1)
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template group")
            self.page.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
