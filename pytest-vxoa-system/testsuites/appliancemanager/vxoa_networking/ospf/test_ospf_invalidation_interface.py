import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.ospf_function,
    pytest.mark.test_ospf_invalidation_interface
]
class TestOSPFInvalidationInterface(unittest.TestCase):
    """
    VXOA-44676:Invalidation test for adding interface of OSPF router.
    author: bdong
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.test_app = self.drive_data['test_apps'][1]
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.test_app)
        assert_true(Login().login())
        
    def test_ospf_invalidation_interface(self):
        self.step.genStep('Enable OSPF function.')
        self.ospf = ospf = ConfOspf()
        en_ospf = ospf.be.switch(ui_name=ospf.el['switch enable_ospf'])
        en_ospf.set(True)
        router_id = self.drive_data['intf_ip'][1]
        self.step.genStep('Set the router ID as "{}"'.format(router_id))
        ospf.be.inputbox(ui_name=ospf.el['inputbox router_id_ctn']).set(router_id)
        
        self.step.genStep('Click button Add to open a dailog of adding interface.')
        ospf.be.button(ui_name=ospf.el['button add_ctn']).click(3)
        ospf.waitWaitingDialogInvisiable()
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        
        self.step.genStep('Change authentication type to MD5.')
        ospf.be.select(ui_name=ospf.el['select authentication'], axes='following', section=dlg_sec).set('MD5')
        
        self.step.genStep('Find all elements need to verify in this dialog.')
        ipb_area_id = ospf.be.inputbox(ui_name=ospf.el['inputbox area_id'], axes='following', section=dlg_sec)
        ipb_cost = ospf.be.inputbox(ui_name=ospf.el['inputbox cost'], axes='following', section=dlg_sec)
        ipb_prio = ospf.be.inputbox(ui_name=ospf.el['inputbox priority'], axes='following', section=dlg_sec)
        ipb_hello_interval = ospf.be.inputbox(ui_name=ospf.el['inputbox hello_interval'], axes='following', section=dlg_sec)
        ipb_dead_interval = ospf.be.inputbox(ui_name=ospf.el['inputbox dead_interval'], axes='following', section=dlg_sec)
        ipb_transmit = ospf.be.inputbox(ui_name=ospf.el['inputbox transmit_delay'], axes='following', section=dlg_sec)
        ipb_retransmit = ospf.be.inputbox(ui_name=ospf.el['inputbox retransmet_interval'], axes='following', section=dlg_sec)
        ipb_md5_key = ospf.be.inputbox(ui_name=ospf.el['inputbox md5_key'], axes='following', section=dlg_sec)
        ipb_md5_pwd = ospf.be.inputbox(ui_name=ospf.el['inputbox md5_password'], axes='following', section=dlg_sec)
        ipb_md5_cfm_pwd = ospf.be.inputbox(ui_name=ospf.el['inputbox md5_confirm_password'], axes='following', section=dlg_sec)
        
        self.step.genStep('Generate test data for all above elements.')
        md5_pwd = genRandomChar(length=12)
        test_dt = []
        test_dt.append([ipb_area_id, random.choice([0, '0.0.0.0']), ['', ospf.el['text err_msg_area_id']], [genRandomChar(length=3), ospf.el['text err_msg_area_id']], ['10.10.10', ospf.el['text err_msg_area_id']], ['10.10.10.256', ospf.el['text err_msg_area_id']]])
        test_dt.append([ipb_cost, random.choice([1, 65535]), ['', ospf.el['text err_msg_cost']], [genRandomChar(length=1), ospf.el['text err_msg_cost']], [0, ospf.el['text err_msg_cost']], [65536, ospf.el['text err_msg_cost']]])
        test_dt.append([ipb_prio, random.choice([0, 255]), ['', ospf.el['text err_msg_prio']], [genRandomChar(length=1), ospf.el['text err_msg_prio']], [256, ospf.el['text err_msg_prio']]])
        test_dt.append([ipb_hello_interval, random.choice([1, 65535]), ['', ospf.el['text err_msg_hello_interval']], [genRandomChar(length=1), ospf.el['text err_msg_hello_interval']], [0, ospf.el['text err_msg_hello_interval']], [65536, ospf.el['text err_msg_hello_interval']]])
        test_dt.append([ipb_dead_interval, random.choice([1, 65535]), ['', ospf.el['text err_msg_dead_interval']], [genRandomChar(length=1), ospf.el['text err_msg_dead_interval']], [0, ospf.el['text err_msg_dead_interval']], [65536, ospf.el['text err_msg_dead_interval']]])
        test_dt.append([ipb_transmit, random.choice([1, 450]), ['', ospf.el['text err_msg_transmit_delay']], [genRandomChar(length=1), ospf.el['text err_msg_transmit_delay']], [0, ospf.el['text err_msg_transmit_delay']], [451, ospf.el['text err_msg_transmit_delay']]])
        test_dt.append([ipb_retransmit, random.choice([1, 65535]), ['', ospf.el['text err_msg_retransmet_interval']], [genRandomChar(length=1), ospf.el['text err_msg_retransmet_interval']], [0, ospf.el['text err_msg_retransmet_interval']], [65536, ospf.el['text err_msg_retransmet_interval']]])
        test_dt.append([ipb_md5_key, random.choice([0, 255]), ['', ospf.el['text err_msg_md5_key']], [genRandomChar(length=1), ospf.el['text err_msg_md5_key']], [256, ospf.el['text err_msg_md5_key']]])
        test_dt.append([ipb_md5_pwd, md5_pwd, ['', ospf.el['text err_msg_md5_pwd']]])
        test_dt.append([ipb_md5_cfm_pwd, md5_pwd, [genRandomChar(length=12), ospf.el['text err_msg_md5_cfm_pwd']]])
        
        for t_dt in test_dt:
            for dt in t_dt[2:]:
                self.step.genStep('Input invalid test data "{}".'.format(dt[0]))
                t_dt[0].set(str(dt[0]) + '\ue007')
                time.sleep(1.5)
                self.step.genStep('Verify error message "{}" is showed.'.format(dt[1]))
                assert_true(ospf.be.text(ui_name=dt[1]).is_displayed())
                self.step.genStep('Input correct data and verify error message is closed.')
                t_dt[0].set(str(t_dt[1]) + '\ue007')
                time.sleep(1.5)
                assert_false(ospf.be.icon(attr=ospf.be.el['common_element']['icon global_msg']).is_displayed())
        
        self.step.genStep('Change authentication type to "Text." and clear the key.')
        ospf.be.select(ui_name=ospf.el['select authentication'], axes='following', section=dlg_sec).set('Text')
        ipb_auth_key = ospf.be.inputbox(ui_name=ospf.el['inputbox auth_key'], axes='following', section=dlg_sec)
        ipb_auth_key.set('')
        ospf.be.button(ui_name=ospf.el['button add'], section=dlg_sec).click()
        time.sleep
        
        self.step.genStep('Verify error message "{}" is shown.'.format(ospf.el['text err_msg_auth_key']))
        assert_true(ospf.be.text(ui_name=ospf.el['text err_msg_auth_key']).is_displayed())
        
        self.step.genStep('Input correct data and verify error message is closed.')
        ipb_auth_key.set(genRandomChar(length=12))
        time.sleep(1.5)
        assert_false(ospf.be.icon(attr=ospf.be.el['common_element']['icon global_msg']).is_displayed())
                
        self.step.genStep('Close the dialog and logout.')
        ospf.be.button(ui_name=ospf.el['button close'], section=dlg_sec).click()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
