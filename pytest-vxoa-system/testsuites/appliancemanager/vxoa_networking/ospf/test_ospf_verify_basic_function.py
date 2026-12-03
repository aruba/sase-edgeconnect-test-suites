import pytest
from api.common.apmgm_dependency import *
import re

pytestmark = [
    pytest.mark.ospf_function,
    pytest.mark.test_ospf_verify_basic_function
]
class TestOSPFVerifyBasicFunction(unittest.TestCase):
    """
    VXOA-44465:Verify basic function of OSPF works well.
    author: bdong
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.drive_data['test_apps'][0])
        assert_true(Login().login())
        
    def test_ospf_verify_basic_function(self):
        self.step.genStep('Enable OSPF function.')
        self.ospf = ospf = ConfOspf()
        en_ospf = ospf.be.switch(ui_name=ospf.el['switch enable_ospf'])
        en_ospf.set(True)
        
        intf1 = 'bvi0'
        router_id = self.drive_data['va_lan_ip'][0]
        self.step.genStep('Set the router ID as "{}"'.format(router_id))
        ospf.be.inputbox(ui_name=ospf.el['inputbox router_id_ctn']).set(router_id)
        
        self.step.genStep('Click button "Add".')
        ospf.be.button(ui_name=ospf.el['button add_ctn']).click(3)
        ospf.waitWaitingDialogInvisiable()
        time.sleep(8)
        
        self.step.genStep('Verify dialog of adding interface is popped out.')
        add_dlg = ospf.be.icon(attr=ospf.el['icon dialog_add_intf'])
        assert_true(add_dlg.is_displayed() and add_dlg.is_enabled())
        
        self.step.genStep('Leave every thing as default and click button "Add".')
        ospf.be.button(ui_name=ospf.el['button add'], section=add_dlg.xpath).click()
        
        self.step.genStep('Apply and wait some time.')
        ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(80)
        
        self.step.genStep('Verify a new interface is showed in the table, and all the value is right.')
        ospf.be.button(ui_name=ospf.el['button refresh_hdr']).click(1)
        ospf.waitWaitingDialogInvisiable()
        assert_equal(['', intf1, 'Up', ospf.el['text backup_router'], ('0.0.0.0'), '1', '1', '', '',''], ospf.tb.data()[0])
        
        self.step.genStep('Verify OSPF neighbor is showed correctly in the table.')
        local_ip = router_id + ' ({})'.format(intf1)
        nb_ip = self.drive_data['br_nb_ip'][0]
        assert_equal([local_ip, nb_ip, nb_ip, 'Full', ospf.el['text designated_router'], ('0.0.0.0')], ospf.tb_nb.data(columns=[ospf.el['table nbr_uptime'], ospf.el['table nbr_details'], ospf.el['table nbr_dead_time']], included=False)[0])
        
        self.step.genStep('Click icon of "{}".'.format(ospf.el['text ospf_state_detail_ctn']))
        ospf.be.icon(attr=ospf.el['icon ospf_state_details']).click()
        
        self.step.genStep('Verify a window of "{}" is popped out.'.format(ospf.el['text ospf_state_detail_ctn']))
        state_detail = ospf.be.icon(attr=ospf.el['icon ospf_detail'])
        assert_true(state_detail.is_displayed() and state_detail.is_enabled())
        
        self.step.genStep('Verify all the values on it is right.')
        normal_detail = ('OSPF State Detail\nClose\nProtocol version2\nExternal LSAs16\nOriginated new LSAs\n'
                            'External LSA Refresh Interval1800Sec\nRoute calculation max delay5000ms\nMinimum LSA interval0ms\n'
                            'Minimum LSA Arrival1000ms\nLink state hold interval0ms')
        real_text = re.sub(r'Originated new LSAs(\d+)', r'Originated new LSAs', state_detail.text, re.M)
        assert_equal(normal_detail, real_text)
        ospf.be.icon(attr=ospf.el['icon close'], ignore_hidden=True).click()
        
        self.step.genStep('Click icon "Details" of OSPF interface.')
        ospf.tb.select(1, ospf.el['table intf_details'], 1)
        
        self.step.genStep('Verify a window of "OSPF State Details" is popped out.')
        intf_detail = ospf.be.icon(attr=ospf.el['icon intf_detail'])
        assert_true(intf_detail.is_displayed() and intf_detail.is_enabled())
        
        self.step.genStep('Verify all the values on it is right.')
        normal_detail_intf = ('OSPF State Detail\nClose\nInterfacebvi0\nRetransmit Interval4Sec\nTransmit Delay1Sec\nHello Interval10Sec\nDead Interval40Sec\nStatusUp\n'
                            'Interface TypeBroadcast\nRouter Priority1\nDesignated Router<redacted-ip>\nBackup Designated Router<redacted-ip>\nLSA Refresh Interval1800Sec\n'
                            'Total Neighbors1\nActive Neighbors1')
        assert_equal(normal_detail_intf, intf_detail.text)
        ospf.be.icon(attr=ospf.el['icon close'], ignore_hidden=True).click()
        
        self.step.genStep('Click icon "Details" of OSPF neighbor.')
        ospf.tb_nb.select(1, ospf.el['table nbr_details'], 1)
        
        self.step.genStep('Verify a window of "OSPF State Details" is popped out.')
        nbr_detail = ospf.be.icon(attr=ospf.el['icon nbr_detail'])
        assert_true(nbr_detail.is_displayed() and nbr_detail.is_enabled())
        
        self.step.genStep('Verify all the values on it is right.')
        normal_detail_nbr = ('OSPF Neighbor Detail\nClose\nLocal IP<redacted-ip> (bvi0)\nNeighbor IP<redacted-ip>\nRouter Id<redacted-ip>\nPriority1\nStateFull\n'
                            'Operation StatusUp\nAdmin StatusUp\nDesignated Router StateDesignated Router\nRoleDesignated Router\nArea0.0.0.0\nDead Times\n'
                            'Up Times\nSuppressed HelloYes\nEvents6')
        real_text = re.sub(r'Dead Time(\d+)s\nUp Time(\d+)s', r'Dead Times\nUp Times', nbr_detail.text, re.M)
        assert_equal(normal_detail_nbr, real_text)
        ospf.be.icon(attr=ospf.el['icon close'], ignore_hidden=True).click()
        
        self.step.genStep('Switch to page "Routes".')
        ospf.be.link(ui_name=ospf.el['link widget_routes_hdr'], section=ospf.el['text title_hdr']).click(5)
        ospf.be.button(ui_name=ospf.be.el['vxoa_conf_routes_tab']['button ospf_learned']).click(3)
        
        self.step.genStep('Route-number of OSPF learned is right.')
        assert_equal(17, len(ospf.tb.data()))
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            appliancePost(RestURL.OSPF_CONFIG_INTF, {})
            appliancePost(RestURL.OSPF_CONFIG_SYSTEM, self.ospf.disable_ospf_cfg)
            Sel().quit()
