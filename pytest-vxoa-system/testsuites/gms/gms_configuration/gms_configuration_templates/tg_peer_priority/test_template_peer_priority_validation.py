import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_peer_priority,
    pytest.mark.test_template_peer_priority_validation
]
class TestTemplatePeerPriorityValidation(unittest.TestCase):
    """
    sel-1165:Verify validation for 'Peer Name' and 'weight'
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())

    def __validation_peer_name(self,peer_name,message):
        self.tg.be.button(ui_name=self.el['button def_add_entry'],section=self.el['text title']).click(1)
        self.tg.tb.set(value={self.peer_name:peer_name})
        assert_equal(self.msg_bar.text, message)
        self.cancel_btn.click(1)

    def __validation_weight(self,weight,message):
        self.tg.be.button(ui_name=self.el['button def_add_entry'],section=self.el['text title']).click(1)
        self.tg.tb.set(value={self.peer_name:genRandomChar(str_type = "alphabet",length=6),self.weight:weight})
        assert_equal(self.msg_bar.text, message)
        self.cancel_btn.click(1)
    
    def test_TemplatePeerPriorityValidation(self):
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tg_el = self.tg.be.el["gms_templates"]
        self.el = self.tg.be.el["gms_templates_peer_priority"]
        self.tg.tb(index=self.el['table peer_name'])
        self.msg_bar = self.tg.be.icon(attr=self.tg.be.el['common_element']['icon global_msg'], comment='Global Message')

        self.groupname = genRandomChar('alphabet', 8)
        self.step.genStep("Create a new template group %s" % self.groupname)
        self.tg.addTempGroup(self.groupname)

        temp = self.tg.el["link tn_peer_priority"]
        self.step.genStep("Switch to '%s' template" % temp)
        self.tg.switchTemplate(temp)

        invalichar1 =  genRandomChar(str_type = "alphabet",length=6)
        invalichar2 =  genRandomChar(str_type = "spec_char",length=6)
        self.peer_name = self.el['table peer_name']
        self.weight = self.el['table priority']
        self.cancel_btn = self.tg.be.button(ui_name=self.tg_el['button cancel'],section=self.tg.be.icon(attr=self.tg.el['icon temp_control_panel']).xpath)
        self.apply_btn = self.tg.be.button(ui_name=self.tg_el['button save'],section=self.tg.be.icon(attr=self.tg.el['icon temp_control_panel']).xpath)

        self.step.genStep("Set space for 'Peer Name', Verify the message:%s" %self.el['text peer_name_space'])
        self.__validation_peer_name(" ",self.el['text peer_name_space'])

        self.step.genStep("Set invalid characters for 'Peer Name', Verify the message:%s" %self.el['text peer_name_invalid'])
        self.__validation_peer_name(invalichar2,self.el['text peer_name_invalid'])

        self.step.genStep("Set '-' for 'Peer Name', Verify the message:%s" %self.el['text peer_name_invalid_start'])
        value = '-'+genRandomChar(str_type = "alphabet",length=3)
        self.__validation_peer_name(value,self.el['text peer_name_invalid_start'])

        self.step.genStep("Set length more than 60 for 'Peer Name', Verify the message:%s" %self.el['text peer_name_invalid_start'])
        self.__validation_peer_name(genRandomChar(str_type = "alphabet",length=61),self.el['text peer_name_length'])

        self.step.genStep("Set duplicate value for 'Peer Name', Verify the message:%s" %self.el['text peer_name_duplicate'])
        self.tg.be.button(ui_name=self.el['button def_add_entry'],section=self.el['text title']).click(1)
        peer_name_value = genRandomChar(str_type = "alphabet",length=6)
        self.tg.tb.set(value={self.peer_name: peer_name_value})
        self.tg.be.button(ui_name=self.el['button def_add_entry'],section=self.el['text title']).click(1)
        self.tg.tb.set(value={self.peer_name: peer_name_value})
        assert_equal(self.msg_bar.text, self.el['text peer_name_duplicate'])
        self.cancel_btn.click(1)

        self.step.genStep("Set the value ' ' for 'Weight', Verify the message:%s" %self.el['text weight_invalid'])
        self.__validation_weight(invalichar2,self.el['text weight_invalid'])

        self.step.genStep("Set the value '-1' and '1024' for 'Weight', Verify the message: %s" %self.el['text weight_len'])
        self.__validation_weight(-1,self.el['text weight_len'])
        self.__validation_weight(1024,self.el['text weight_len'])

    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

