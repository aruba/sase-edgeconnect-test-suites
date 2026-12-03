import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.peer_priority,
    pytest.mark.test_peer_priority_validation
]
class TestPeerPriorityValidation(unittest.TestCase):
    """
    sel-1151:Verify validation for 'Peer Name' and 'weight'
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfPeerPriority()
        self.msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'], comment='Global Message')

    def __validation_peer_name(self,peer_name,message):
        self.add_btn.click(1)
        self.page.tb.set(value={self.peer_name:peer_name})
        assert_equal(self.msg_bar.text, message)
        self.cancel_btn.click(1)

    def __validation_weight(self,weight,message):
        self.add_btn.click(1)
        self.page.tb.set(value={self.peer_name:genRandomChar(str_type = "alphabet",length=6),self.weight:weight})
        assert_equal(self.msg_bar.text, message)
        self.cancel_btn.click(1)
    
    def test_PeerPriorityValidation(self):
        invalichar1 =  genRandomChar(str_type = "alphabet",length=6)
        invalichar2 =  genRandomChar(str_type = "spec_char",length=6)
        self.peer_name = self.page.el['table peer_name']
        self.weight = self.page.el['table priority']
        self.add_btn = self.page.be.button(ui_name=self.page.el['button def_add_entry'])
        self.cancel_btn = self.page.be.button(ui_name=self.page.el['button def_cancel'])
        self.apply_btn = self.page.be.button(ui_name=self.page.el['button def_apply'])

        self.step.genStep("Set space for 'Peer Name', Verify the message:%s" %self.page.el['text peer_name_space'])
        self.__validation_peer_name(" ",self.page.el['text peer_name_space'])

        self.step.genStep("Set invalid characters for 'Peer Name', Verify the message:%s" %self.page.el['text peer_name_invalid'])
        self.__validation_peer_name(invalichar2,self.page.el['text peer_name_invalid'])

        self.step.genStep("Set length more than 60 for 'Peer Name', Verify the message:%s" %self.page.el['text peer_name_length'])
        self.__validation_peer_name(genRandomChar(str_type = "alphabet",length=61),self.page.el['text peer_name_length'])

        self.step.genStep("Set '-' for 'Peer Name', Verify the message:%s" %self.page.el['text peer_name_invalid_start'])
        value = '-'+genRandomChar(str_type = "alphabet",length=3)
        self.__validation_peer_name(value,self.page.el['text peer_name_invalid_start'])

        self.step.genStep("Set duplicate value for 'Peer Name', Verify the message:%s" %self.page.el['text peer_name_duplicate'])
        self.add_btn.click(1)
        peer_name_value = genRandomChar(str_type = "alphabet",length=6)
        self.page.tb.set(value={self.peer_name: peer_name_value})
        self.add_btn.click(1)
        self.page.tb.set(value={self.peer_name: peer_name_value})
        assert_equal(self.msg_bar.text, self.page.el['text peer_name_duplicate'])
        self.cancel_btn.click(1)

        self.step.genStep("Set the value ' ' for 'Weight', Verify the message:%s" %self.page.el['text weight_invalid'])
        self.__validation_weight(invalichar2,self.page.el['text weight_invalid'])

        self.step.genStep("Set the value '-1' and '1024' for 'Weight', Verify the message: %s" %self.page.el['text weight_len'])
        self.__validation_weight(-1,self.page.el['text weight_len'])
        self.__validation_weight(1024,self.page.el['text weight_len'])

    def tearDown(self):
        try:
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
            self.page.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

