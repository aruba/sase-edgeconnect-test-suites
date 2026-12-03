import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.ospf_function,
    pytest.mark.test_ospf_adding_interface
]
class TestOSPFAddingInterface(unittest.TestCase):
    """
    VXOA-44470:Verify function about adding interface works well. 
    author: bdong
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.test_app = self.drive_data['test_apps'][1]
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.test_app)
        assert_true(Login().login())
        
    def test_ospf_adding_interface(self):
        self.step.genStep('Enable OSPF function.')
        self.ospf = ospf = ConfOspf()
        en_ospf = ospf.be.switch(ui_name=ospf.el['switch enable_ospf'])
        en_ospf.set(True)
        
        router_id = self.drive_data['intf_ip'][1]
        self.step.genStep('Set the router ID as "{}"'.format(router_id))
        ospf.be.inputbox(ui_name=ospf.el['inputbox router_id_ctn']).set(router_id)
        
        self.step.genStep('Click button "Add".')
        ospf.be.button(ui_name=ospf.el['button add_ctn']).click(3)
        ospf.waitWaitingDialogInvisiable()
        time.sleep(8)
        
        self.step.genStep('Verify dialog of adding interface is popped out.')
        add_dlg = ospf.be.icon(attr=ospf.el['icon dialog_add_intf'])
        assert_true(add_dlg.is_displayed() and add_dlg.is_enabled())
        
        self.step.genStep('Verify element "{}" in this dialog is displayed.'.format(ospf.el['text add_title']))
        dlg_sec = add_dlg.xpath
        dlg_title = ospf.be.text(ui_name=ospf.el['text add_title'], section=dlg_sec)
        assert_true(dlg_title.is_displayed())
        
        self.step.genStep('Verify element "{}" in this dialog is displayed.'.format('Close icon'))
        close_icon = ospf.be.icon(attr=ospf.el['icon close'], section=dlg_sec)
        assert_true(close_icon.is_displayed())
        
        self.step.genStep('Verify element "{}" in this dialog is displayed.'.format(ospf.el['select interface']))
        sel_intf = ospf.be.select(ui_name=ospf.el['select interface'], section=dlg_sec)
        assert_true(sel_intf.is_displayed())
        
        self.step.genStep(('Verify element "{}" in this dialog is displayed and default value is "0.0.0.0".').format(ospf.el['inputbox area_id']))
        area_id = ospf.be.inputbox(ui_name=ospf.el['inputbox area_id'], section=dlg_sec)
        assert_true(area_id.is_displayed())
        assert_equal(area_id.value, ("0.0.0.0"))
        
        self.step.genStep('Verify element "{}" in this dialog is displayed.'.format(ospf.el['text area_id']))
        icon_text_area_id = ospf.be.icon(attr=ospf.el['icon text_area_id'], section=dlg_sec, attr_partial=True)
        assert_true(icon_text_area_id.is_displayed())
        assert_equal(icon_text_area_id.text.replace('\n', ''), ospf.el['text area_id'])
        
        self.step.genStep('Verify element "{}" in this dialog is displayed and default value is 1.'.format(ospf.el['inputbox cost']))
        ipb_cost = ospf.be.inputbox(ui_name=ospf.el['inputbox cost'], axes='following', section=dlg_sec)
        assert_true(ipb_cost.is_displayed())
        assert_equal(ipb_cost.value, "1")
        
        self.step.genStep('Verify element "{}" in this dialog is displayed and default value is 1.'.format(ospf.el['inputbox priority']))
        ipb_prio = ospf.be.inputbox(ui_name=ospf.el['inputbox priority'], axes='following', section=dlg_sec)
        assert_true(ipb_prio.is_displayed())
        assert_equal(ipb_prio.value, "1")
        
        self.step.genStep('Verify element "{}" in this dialog is displayed.'.format(ospf.el['text admin_status']))
        text_admin_status = ospf.be.text(ui_name=ospf.el['text admin_status'], axes='following', section=dlg_sec)
        assert_true(text_admin_status.is_displayed())
        
        self.step.genStep('Verify element "UP" in this dialog is displayed.')
        icon_up = ospf.be.icon(attr=ospf.el['icon up'], section=dlg_sec)
        assert_true(icon_up.is_displayed())
        assert_equal(icon_up.text.strip(), ospf.el['text up'])
        
        self.step.genStep('Verify element "{}" in this dialog is displayed.'.format(ospf.el['text down']))
        text_down = ospf.be.text(ui_name=ospf.el['text down'], axes='following', section=dlg_sec)
        assert_true(text_down.is_displayed())
        
        self.step.genStep('Verify element "{}" in this dialog is displayed and default value is 10.'.format(ospf.el['inputbox hello_interval']))
        ipb_hello_interval = ospf.be.inputbox(ui_name=ospf.el['inputbox hello_interval'], axes='following', section=dlg_sec)
        assert_true(ipb_hello_interval.is_displayed())
        assert_equal(ipb_hello_interval.value, "10")
        
        self.step.genStep('Verify element "{}" in this dialog is displayed and default value is 40.'.format(ospf.el['inputbox dead_interval']))
        ipb_dead_interval = ospf.be.inputbox(ui_name=ospf.el['inputbox dead_interval'], axes='following', section=dlg_sec)
        assert_true(ipb_dead_interval.is_displayed())
        assert_equal(ipb_dead_interval.value, "40")
        
        self.step.genStep('Verify element "{}" in this dialog is displayed and default value is 1.'.format(ospf.el['inputbox transmit_delay']))
        ipb_trans_delay = ospf.be.inputbox(ui_name=ospf.el['inputbox transmit_delay'], axes='following', section=dlg_sec)
        assert_true(ipb_trans_delay.is_displayed())
        assert_equal(ipb_trans_delay.value, "1")
        
        self.step.genStep('Verify element "{}" in this dialog is displayed and default value is 4.'.format(ospf.el['inputbox retransmet_interval']))
        ipb_retrans_interval = ospf.be.inputbox(ui_name=ospf.el['inputbox retransmet_interval'], axes='following', section=dlg_sec)
        assert_true(ipb_retrans_interval.is_displayed())
        assert_equal(ipb_retrans_interval.value, '4')
        
        self.step.genStep('Verify element "{}" in this dialog is displayed and default value is "None".'.format(ospf.el['select authentication']))
        sel_auth = ospf.be.select(ui_name=ospf.el['select authentication'], axes='following', section=dlg_sec)
        assert_true(sel_auth.is_displayed())
        assert_equal(sel_auth.value, "None")
        
        self.step.genStep('Verify element "{}" in this dialog is displayed and default value is "".'.format(ospf.el['inputbox comment']))
        ipb_comment = ospf.be.textarea(ui_name=ospf.el['inputbox comment'], axes='following', section=dlg_sec)
        assert_true(ipb_comment.is_displayed())
        assert_equal(ipb_comment.value, "")
        
        self.step.genStep('Verify button "{}" and "{}" are displayed and enabled.'.format(ospf.el['button add'], ospf.el['button close']))
        btn_add = ospf.be.button(ui_name=ospf.el['button add'], section=dlg_sec)
        btn_close = ospf.be.button(ui_name=ospf.el['button close'], section=dlg_sec)
        assert_true(btn_add.is_displayed() and btn_add.is_enabled())
        assert_true(btn_close.is_displayed() and btn_close.is_enabled())
        
        comment_chars = "Test interface:VXOA-44470"
        intf1 = 'lan0'
        self.step.genStep('Select interface as lan0, area id as "{}", change Cost and Priority as 2, set the comment as "{}".'.format(self.drive_data['area_id'][0], comment_chars))
        sel_intf.set(intf1)
        area_id.set(self.drive_data['area_id'][0])
        ipb_cost.set(2)
        ipb_prio.set(2)
        ipb_comment.set(comment_chars)
        
        self.step.genStep('Click button add, verify a new interface is added in the table and every value is right.')
        btn_add.click(1)
        assert_true(['', intf1, 'Up', '', self.drive_data['area_id'][0], '2', '2', comment_chars, '', ''] in ospf.tb.data())
        
        self.step.genStep('Apply and wait some time.')
        ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(60)
        ospf.be.button(ui_name=ospf.el['button refresh_hdr']).click(1)
        ospf.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify values of the interface is right.')
        assert_true(['', intf1, 'Up', 'Backup Designated Router', self.drive_data['area_id'][0], '2', '2', comment_chars, '', ''] in ospf.tb.data())
        
        self.step.genStep('Verify the details of the interface is right.')
        ospf.tb.select(1, ospf.el['table intf_details'], 1)
        detail_text = ospf.be.icon(attr=ospf.el['icon intf_detail']).text
        ospf.be.icon(attr=ospf.el['icon close'], ignore_hidden=True).click()
        expect_text = ('OSPF State Detail\nClose\nInterfacelan0\nRetransmit Interval4Sec\nTransmit Delay1Sec\n'
                        'Hello Interval10Sec\nDead Interval40Sec\nStatusUp\nInterface TypeBroadcast\nRouter Priority2\n'
                        'Designated Router<redacted-ip>\nBackup Designated Router<redacted-ip>\nLSA Refresh Interval1800Sec\n'
                        'Total Neighbors1\nActive Neighbors1')
        assert_equal(detail_text, expect_text)
        
        self.step.genStep('Verify status of the OSPF   rouer can become to Full.')
        local_ip = router_id + ' ({})'.format(intf1)
        nb_ip = self.drive_data['nb_ip'][0]
        assert_equal([local_ip, nb_ip, nb_ip, 'Full', ospf.el['text designated_router'], self.drive_data['area_id'][0]], ospf.tb_nb.data(columns=[ospf.el['table nbr_uptime'], ospf.el['table nbr_details'], ospf.el['table nbr_dead_time']], included=False)[0])
        
        self.step.genStep('Click button add to add another interface.')
        ospf.be.button(ui_name=ospf.el['button add_ctn']).click(3)
        ospf.waitWaitingDialogInvisiable()
        time.sleep(8)
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        
        self.step.genStep('Change area id and click close icon.')
        ospf.be.inputbox(ui_name=ospf.el['inputbox area_id'], section=dlg_sec).set('1234')
        ospf.be.icon(attr=ospf.el['icon close'], ignore_hidden=True, section=dlg_sec).click()
        
        self.step.genStep('Verify no interface is added.')
        assert_equal(1, len(ospf.tb.data()))
        
        self.step.genStep('Click button add to add another interface.')
        ospf.be.button(ui_name=ospf.el['button add_ctn']).click(3)
        ospf.waitWaitingDialogInvisiable()
        time.sleep(8)
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        
        self.step.genStep('Change area id and click close icon.')
        ospf.be.inputbox(ui_name=ospf.el['inputbox area_id'], section=dlg_sec).set('7895')
        ospf.be.button(ui_name=ospf.el['button close'], section=dlg_sec).click()
        
        self.step.genStep('Verify no interface is added.')
        assert_equal(1, len(ospf.tb.data()))
        
        self.step.genStep('Click button add to add another interface.')
        ospf.be.button(ui_name=ospf.el['button add_ctn']).click(3)
        ospf.waitWaitingDialogInvisiable()
        time.sleep(8)
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        
        self.step.genStep('Change all the values.')
        ospf.be.inputbox(ui_name=ospf.el['inputbox area_id'], section=dlg_sec).set(self.drive_data['area_id'][0])
        ospf.be.inputbox(ui_name=ospf.el['inputbox cost'], axes='following', section=dlg_sec).set('3')
        ospf.be.inputbox(ui_name=ospf.el['inputbox priority'], axes='following', section=dlg_sec).set('3')
        ospf.be.text(ui_name=ospf.el['text down'], axes='following', section=dlg_sec).click()
        ospf.be.inputbox(ui_name=ospf.el['inputbox hello_interval'], axes='following', section=dlg_sec).set('11')
        ospf.be.inputbox(ui_name=ospf.el['inputbox dead_interval'], axes='following', section=dlg_sec).set('41')
        ospf.be.inputbox(ui_name=ospf.el['inputbox transmit_delay'], axes='following', section=dlg_sec).set('10')
        ospf.be.inputbox(ui_name=ospf.el['inputbox retransmet_interval'], axes='following', section=dlg_sec).set('40')
        ospf.be.select(ui_name=ospf.el['select authentication'], axes='following', section=dlg_sec).set('MD5')
        ospf.be.inputbox(ui_name=ospf.el['inputbox md5_key'], axes='following', section=dlg_sec).set('255')
        ospf.be.inputbox(ui_name=ospf.el['inputbox md5_password'], axes='following', section=dlg_sec).set('asdf')
        ospf.be.inputbox(ui_name=ospf.el['inputbox md5_confirm_password'], axes='following', section=dlg_sec).set('asdf')
        ospf.be.textarea(ui_name=ospf.el['inputbox comment'], axes='following', section=dlg_sec).set(comment_chars)
        
        self.step.genStep('Click button add, verify a new interface is added in the table and every value is right.')
        ospf.be.button(ui_name=ospf.el['button add'], section=dlg_sec).click(1)
        intf2 = 'wan0'
        tb_dt = ospf.tb.data()
        assert_true(['', intf2, 'Down', '', self.drive_data['area_id'][0], '3', '3', comment_chars, '', ''] in tb_dt)
        assert_equal(2, len(tb_dt))
        
        self.step.genStep('Apply and wait some time.')
        ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(60)
        ospf.be.button(ui_name=ospf.el['button refresh_hdr']).click(1)
        ospf.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify values of the interface is right.')
        assert_true(['', intf2, 'Down', 'Down', self.drive_data['area_id'][0], '3', '3', comment_chars, '', ''] in ospf.tb.data())
        
        self.step.genStep('Verify the details of the interface is right.')
        ospf.tb.select(2, ospf.el['table intf_details'], 1)
        detail_text = ospf.be.icon(attr=ospf.el['icon intf_detail']).text
        ospf.be.icon(attr=ospf.el['icon close'], ignore_hidden=True).click()
        expect_text = ('OSPF State Detail\nClose\nInterfacewan0\nRetransmit Interval40Sec\nTransmit Delay10Sec\nHello Interval11Sec\n'
                        'Dead Interval41Sec\nStatusDown\nInterface TypeBroadcast\nRouter Priority3\nDesignated Router0.0.0.0\nBackup Designated Router0.0.0.0\n'
                        'LSA Refresh Interval1800Sec\nTotal Neighbors0\nActive Neighbors0')
        assert_equal(detail_text, expect_text)
        
        self.step.genStep('Verify still only one ospf neighbor is showed in table.')
        assert_equal(1, len(ospf.tb_nb.data()))
        
        self.step.genStep('Verify button for adding interface is disabled.')
        assert_false(ospf.be.button(ui_name=ospf.el['button add_ctn']).is_enabled())
    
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
