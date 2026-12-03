import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.peerprioritytab,
    pytest.mark.test_peer_priority_tab_edit_validation
]
class TestPeerPriorityEditValidation(unittest.TestCase):
    """
    Function validation after click edit
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.tree.select(self.appliance_1)
        self.menu = Menu()
        self.report = PeerPrioritytab()
        self.common_el = self.report.be.el['common_element']
        self.report.vel=self.report.be.el['vxoa_conf_peer_priority']
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'], comment='Global Message')

    def __validation_peer_name(self,peer_name,message):
        self.add_btn.click(1)
        self.report.vtb.set(value={self.peer_name:peer_name})
        assert_equal(self.msg_bar.text, message)
        self.cancel_btn.click(1)

    def __validation_weight(self,weight,message):
        self.add_btn.click(1)
        self.report.vtb.set(value={self.peer_name:genRandomChar(str_type = "alphabet",length=6),self.weight:weight})
        assert_equal(self.msg_bar.text, message)
        self.cancel_btn.click(1)
    
    def test_PeerPriorityEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=20)
        self.report.vtb = self.report.tb(table=self.edit_section)
        
        invalichar1 =  genRandomChar(str_type = "alphabet",length=6)
        invalichar2 =  genRandomChar(str_type = "spec_char",length=6)
        self.peer_name = self.report.vel['table peer_name']
        self.weight = self.report.vel['table priority']
        self.add_btn = self.report.be.button(ui_name=self.report.vel['button def_add_entry'],section=self.edit_section)
        self.cancel_btn = self.report.be.button(ui_name=self.report.vel['button def_cancel'],section=self.edit_section)
        self.apply_btn = self.report.be.button(ui_name=self.report.vel['button def_apply'],section=self.edit_section)

        self.step.genStep("Set space for 'Peer Name', Verify the message:%s" %self.report.vel['text peer_name_space'])
        self.__validation_peer_name(" ",self.report.vel['text peer_name_space'])

        self.step.genStep("Set invalid characters for 'Peer Name', Verify the message:%s" %self.report.vel['text peer_name_invalid'])
        self.__validation_peer_name(invalichar2,self.report.vel['text peer_name_invalid'])

        self.step.genStep("Set length more than 60 for 'Peer Name', Verify the message:%s" %self.report.vel['text peer_name_length'])
        self.__validation_peer_name(genRandomChar(str_type = "alphabet",length=61),self.report.vel['text peer_name_length'])

        self.step.genStep("Set '-' for 'Peer Name', Verify the message:%s" %self.report.vel['text peer_name_invalid_start'])
        value = '-'+genRandomChar(str_type = "alphabet",length=3)
        self.__validation_peer_name(value,self.report.vel['text peer_name_invalid_start'])

        self.step.genStep("Set duplicate value for 'Peer Name', Verify the message:%s" %self.report.vel['text peer_name_duplicate'])
        self.add_btn.click(1)
        peer_name_value = genRandomChar(str_type = "alphabet",length=6)
        self.report.vtb.set(value={self.peer_name: peer_name_value})
        self.add_btn.click(1)
        self.report.vtb.set(value={self.peer_name: peer_name_value})
        assert_equal(self.msg_bar.text, self.report.vel['text peer_name_duplicate'])
        self.cancel_btn.click(1)

        self.step.genStep("Set the value ' ' for 'Weight', Verify the message:%s" %self.report.vel['text weight_invalid'])
        self.__validation_weight(invalichar2,self.report.vel['text weight_invalid'])

        self.step.genStep("Set the value '-1' and '1024' for 'Weight', Verify the message: %s" %self.report.vel['text weight_len'])
        self.__validation_weight(-1,self.report.vel['text weight_len'])
        self.__validation_weight(1024,self.report.vel['text weight_len'])
        
    def tearDown(self):
        try:
            self.report.vtb.delete()
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

