import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_user_defined_apps,
    pytest.mark.test_template_groups_UDA_validation
]
class TestTemplateGroupsUDAValidation(unittest.TestCase):
    """
    Verify App name, Priority, Source, Destination and Port Validations
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_templateGroupsUDAValidation(self):
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        el = self.tg.be.el['gms_templates_uda']
        temp = self.tg.el['link tn_uda']
        self.panel = self.tg.be.icon(attr=self.tg.el['icon temp_control_panel']).xpath
        
        self.step.genStep("create a new template group")
        self.tgname = genRandomChar('alphabet', 8)
        self.tg.addTempGroup(self.tgname)
        
        self.step.genStep("Switch to '%s' template." % temp)
        self.tg.switchTemplate(temp)
        
        self.step.genStep("Add a new rule")
        self.tg.be.button(ui_name=el['button add_rule']).click()
        self.tg.tb.set(value={el['table protocol']:'tcp'})
        
        self.step.genStep('Generate values for validation')
        info = {el['table priority']:{el['text invalid_priority1']:['\ue003', genRandomChar('alphabet',length=1), '&', random.randint(1000,50000)/10*10, False], 
                                      el['text invalid_priority2']:['0', '50001', random.randint(1000,50000)/10*10, False]},
                el['table application']:{el['text invalid_application1']:['\ue003', genRandomChar('alphabet', 8), False],
                                         el['text invalid_application3']:['&', genRandomChar('alphabet', 8), False]},
                el['table source_ip']:{el['text invalid_src_dest_ip1'] % '':['\ue003', ('0.0.0.0/16,0.0.0.0/24,0.0.0.0/32'), False],
                                       el['text invalid_src_dest_ip1']:[(lab_credentials.get('ip_0013')), '::/16,::/24,::/32', True],
                                       el['text invalid_src_dest_ip2']:['1.1.1/8', ('0.0.0.0/0'), True],
                                       el['text invalid_src_dest_ip3']:[(lab_credentials.get('ip_0013') + '/0'), ('0.0.0.0/0'), False],
                                       el['text invalid_src_dest_ip4']:[(lab_credentials.get('ip_0012') + '-256'), ('0.0.0.0/0'), False],
                                       el['text invalid_src_dest_ip5']:[(lab_credentials.get('ip_0012') + '/33'), ('0.0.0.0/0'), False],
                                       el['text invalid_src_dest_ip6']:[(lab_credentials.get('ip_0012') + '/-300'), ('0.0.0.0/0'), False],
                                       el['text invalid_src_dest_ip7']:[('0.0.0.0/0 ' + lab_credentials.get('ip_0012') + '/24'), (lab_credentials.get('ip_0012') + '/24 0.0.0.0/0'), ('0.0.0.0/0'), False]},
                el['table dest_ip']:{el['text invalid_src_dest_ip1'] % '':['\ue003', ('0.0.0.0/16,0.0.0.0/24,0.0.0.0/32'), False],
                                     el['text invalid_src_dest_ip1']:[(lab_credentials.get('ip_0013')), '::/16,::/24,::/32', True],
                                     el['text invalid_src_dest_ip2']:['1.1.1/8', ('0.0.0.0/0'), True],
                                     el['text invalid_src_dest_ip3']:[(lab_credentials.get('ip_0013') + '/0'), ('0.0.0.0/0'), False],
                                     el['text invalid_src_dest_ip4']:[(lab_credentials.get('ip_0012') + '-256'), ('0.0.0.0/0'), False],
                                     el['text invalid_src_dest_ip5']:[(lab_credentials.get('ip_0012') + '/33'), ('0.0.0.0/0'), False],
                                     el['text invalid_src_dest_ip6']:[(lab_credentials.get('ip_0012') + '/-300'), ('0.0.0.0/0'), False],
                                     el['text invalid_src_dest_ip7']:[('0.0.0.0/0 ' + lab_credentials.get('ip_0012') + '/24'), (lab_credentials.get('ip_0012') + '/24 0.0.0.0/0'), ('0.0.0.0/0'), False]},
                el['table port']:{el['text invalid_src_dest_port1'] % '':['\ue003', '3,45,456,56564', False],
                                  el['text invalid_src_dest_port1']:['65536', genRandomChar('alphabet',length=1), '&', random.randint(0,65535), True],
                                  el['text invalid_src_dest_port2']:["6-65536", random.randint(0,65535), True],
                                  el['text invalid_src_dest_port3']:["0-6", random.randint(0,65535), True]},
                el['table interface']:{el['text invalid_interface2']:['any.0', 'wan0.4095', 'lan0', False],
                                       el['text invalid_interface3']:[0, '4095', 'lan0.1', False]}}
                

        msg_bar = self.tg.be.icon(attr=self.tg.be.el['common_element']['icon global_msg'])
        
        for col,err_val in list(info.items()):
            is_textarea = "Source " in col or "Dest " in col or "Port" in col
            for err, vals in list(err_val.items()):
                is_combined_msg = vals.pop()
                valid_val = vals.pop()
                for val in vals:
                    self.step.genStep('Set invalid value "%s" for field "%s"' % (val, col))
                    if is_textarea:
                        self.tg.tb.select(column=col)
                        self.tg.be.textarea(comment=col).set(val)
                    else:
                         self.tg.tb.set(value={col:val})

                    if is_combined_msg: exp_err = err % val
                    else: exp_err = err
                    self.step.genStep('Error "%s" should be displayed' % exp_err.strip())
                    assert_true(msg_bar.is_displayed())
                    assert_equal(msg_bar.text, exp_err.strip())
                    if is_textarea:
                        self.tg.be.textarea(comment=col).set(valid_val)
                        assert_false(msg_bar.is_displayed())
                        self.tg.be.button(ui_name='Close').click()
                    else:
                        self.tg.tb.set(value={col:valid_val})
                        self.tg.tb.select(column=el['table application'])
                        assert_false(msg_bar.is_displayed())
                        

    def tearDown(self):
        try:
            self.step.genStep("Delete the new template group")
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
