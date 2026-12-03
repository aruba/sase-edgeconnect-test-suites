import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.ospf_function,
    pytest.mark.test_ospf_interface_authentication
]
class TestOSPFInterfaceAuthentication(unittest.TestCase):
    """
    VXOA-46197:Verify authentication setting about interface can be configured correctly.
    author: bdong
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.test_app = self.drive_data['test_apps'][1]
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.test_app)
        assert_true(Login().login())
        
    def test_ospf_interface_authentication(self):
        self.step.genStep('Enable OSPF function.')
        self.ospf = ospf = ConfOspf()
        en_ospf = ospf.be.switch(ui_name=ospf.el['switch enable_ospf'])
        en_ospf.set(True)
        
        router_id = self.drive_data['intf_ip'][1]
        self.step.genStep('Set the router ID as "{}".'.format(router_id))
        ospf.be.inputbox(ui_name=ospf.el['inputbox router_id_ctn']).set(router_id)
        
        self.step.genStep('Add an interface with configuring authentication to "Text" and correct authentication key.')
        ospf.be.button(ui_name=ospf.el['button add_ctn']).click(3)
        ospf.waitWaitingDialogInvisiable()
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        intf1 = ospf.be.select(ui_name=ospf.el['select interface'], axes='following', section=dlg_sec).value
        ospf.be.inputbox(ui_name=ospf.el['inputbox area_id'], axes='following', section=dlg_sec).set(self.drive_data['area_id'][0])
        ospf.be.select(ui_name=ospf.el['select authentication'], axes='following', section=dlg_sec).set('Text')
        auth_key = genRandomChar(str_type="alphabet", length=12)
        ospf.be.inputbox(ui_name=ospf.el['inputbox auth_key'], axes='following', section=dlg_sec).set(auth_key)
        ospf.be.button(ui_name=ospf.el['button add'], axes='following', section=dlg_sec).click(1)
        ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(3)
        ospf.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify setting of authentication is saved through checking REST URL.')
        rest_dt = applianceGet(RestURL.OSPF_CONFIG_INTF)
        assert_equal(rest_dt[intf1]['authType'],'Text')
        assert_equal(rest_dt[intf1]['authKey'],auth_key)
        
        self.step.genStep('Click icon of "Edit" to reopen the interface dialog.')
        ospf.tb.select(1, ospf.el['table intf_edit'], 1)
        ospf.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify setting of authentication is saved through checking web UI.')
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        assert_equal('Text', ospf.be.select(ui_name=ospf.el['select authentication'], axes='following', section=dlg_sec).value)
        assert_equal(auth_key, ospf.be.inputbox(ui_name=ospf.el['inputbox auth_key'], axes='following', section=dlg_sec).value)
        
        self.step.genStep('Change type of anthentication to MD5 with correct password and then click button "Update".')
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        ospf.be.select(ui_name=ospf.el['select authentication'], axes='following', section=dlg_sec).set('MD5')
        md5_key = random.choice([0, 255])
        ospf.be.inputbox(ui_name=ospf.el['inputbox md5_key'], axes='following', section=dlg_sec).set(md5_key)
        md5_pwd = genRandomChar(str_type="alphabet", length=12)
        ospf.be.inputbox(ui_name=ospf.el['inputbox md5_password'], axes='following', section=dlg_sec).set(md5_pwd)
        ospf.be.inputbox(ui_name=ospf.el['inputbox md5_confirm_password'], axes='following', section=dlg_sec).set(md5_pwd)
        ospf.be.button(ui_name=ospf.el['button update'], section=dlg_sec).click(1)
        ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(1.5)
        ospf.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify setting of authentication is saved through checking REST URL.')
        rest_dt = applianceGet(RestURL.OSPF_CONFIG_INTF)
        assert_equal(rest_dt[intf1]['authType'],'MD5')
        assert_equal(rest_dt[intf1]['md5Key'],md5_key)
        assert_equal(rest_dt[intf1]['md5Password'],md5_pwd)
        
        self.step.genStep('Click icon of "Edit" to reopen the interface dialog.')
        ospf.tb.select(1, ospf.el['table intf_edit'], 1)
        ospf.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify setting of authentication is saved through checking web UI.')
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        assert_equal('MD5', ospf.be.select(ui_name=ospf.el['select authentication'], axes='following', section=dlg_sec).value)
        assert_equal(str(md5_key), ospf.be.inputbox(ui_name=ospf.el['inputbox md5_key'], axes='following', section=dlg_sec).value)
        assert_equal(md5_pwd, ospf.be.inputbox(ui_name=ospf.el['inputbox md5_password'], axes='following', section=dlg_sec).value)
        assert_equal(md5_pwd, ospf.be.inputbox(ui_name=ospf.el['inputbox md5_confirm_password'], axes='following', section=dlg_sec).value)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep('Restore everything.')
            appliancePost(RestURL.OSPF_CONFIG_INTF, {})
            appliancePost(RestURL.OSPF_CONFIG_SYSTEM, self.ospf.disable_ospf_cfg)
            Sel().quit()
