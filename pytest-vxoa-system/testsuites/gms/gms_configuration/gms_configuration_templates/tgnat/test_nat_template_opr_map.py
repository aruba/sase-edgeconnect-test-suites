import pytest
from api.common.gms_apmgm_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgnat,
    pytest.mark.test_TgNatOprMap
]
class TestTgNatOprMap(unittest.TestCase):
    """
    Sel-824:Verify new map can be added, renamed, activated, and deleted.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(LoginGms().login())
        self.tg =  TemplateGroupsGms()
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["gms_templates_nat"].items()) + list(self.tg.be.el["gms_main_menu"].items()))
        self.tg.tb(index=self.els['table hdr_pri'])
       
    def test_TgNatOprMap(self):
        self.step.genStep('Open page templates and create a test group.')
        MenuGms().open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        self.temp = genRandomChar("alphabet", 8)
        self.tg.addTempGroup(self.temp)
        self.tg.switchTempGroup(self.temp)
        
        self.step.genStep('Select template NAT and click advanced-button.')
        self.tg.switchTemplate(self.els["link tn_nat"])
        time.sleep(3)
        ctn_sec = self.tg.be.icon(attr=self.els['icon ctn_sec']).xpath
        adv_sec = self.tg.be.icon(attr=self.els['icon ad_content'], section=ctn_sec)
        map_btns_sec = self.tg.be.icon(attr=self.els['icon map_btns']).xpath
        self.tg.be.icon(attr=self.els['icon adv_btn'], section=ctn_sec).click()
        
        self.step.genStep('Click button to add map and verify a window of "Creat NAT Map" is popped out.')
        map_btns_sec = self.tg.be.icon(attr=self.els['icon map_btns']).xpath
        btn_add_map = self.tg.be.button(ui_name=self.els['button add_map'], section=map_btns_sec)
        btn_add_map.click(1)
        assert_true(self.tg.be.text(ui_name=self.els['text create_nat_map']).is_displayed())
        
        self.step.genStep('Verify input box of "Map Name" is showed.')
        ipb_name = self.tg.be.inputbox(ui_name=self.els['inputbox map_name'], section=self.els['text create_nat_map'])
        assert_true(ipb_name.is_displayed())
        
        self.step.genStep('Verify buttons "Add" and "Cancel" is showed, and "Add" is disabled, "Cancel" is enabled.')
        btn_add = self.tg.be.button(ui_name=self.els['button add'], section=self.els['text create_nat_map'])
        btn_cancel = self.tg.be.button(ui_name=self.els['button cancel'], section=self.els['text create_nat_map'])
        assert_true(btn_add.is_displayed() and (not btn_add.is_enabled()))
        assert_true(btn_cancel.is_displayed() and btn_cancel.is_enabled())
        
        self.step.genStep('Input a random string for the name.')
        name1 = genRandomChar('alphabet', 7)
        ipb_name.set(name1)
        
        self.step.genStep('Verify buttons "Add"  and "Cancel" are all enabled.')
        assert_true(btn_add.is_displayed() and btn_add.is_enabled())
        assert_true(btn_cancel.is_displayed() and btn_cancel.is_enabled())
        
        self.step.genStep('Click "Cancel" button.')
        btn_cancel.click(1)
        
        self.step.genStep('Verify the new map is not added.')
        map_slt = self.tg.be.select(comment='Map Selector.', section=map_btns_sec)
        org_map = map_slt.value
        assert_false(name1 in map_slt.options)
        
        self.step.genStep('Click "Add Map" button again.')
        btn_add_map.click(1)
        
        self.step.genStep('Input a name and click add.')
        self.tg.be.inputbox(ui_name=self.els['inputbox map_name'], section=self.els['text create_nat_map'], ignore_hidden=True).set(name1)
        self.tg.be.button(ui_name=self.els['button add'], section=self.els['text create_nat_map'], ignore_hidden=True).click(1)
        
        self.step.genStep('Verify new map is added into web page.')
        assert_equal(map_slt.value, name1)
        
        self.step.genStep('Verify the new map is empty.')
        act_def = self.tg.tb.data('', False)
        assert_equal([], act_def)
        
        self.step.genStep('Set current map as active.')
        self.tg.be.checkbox(ui_name=self.els['checkbox active_map'], section=map_btns_sec, axes='preceding-sibling').set(True)
        
        self.step.genStep('Click button to rename map.')
        btn_rnm_map = self.tg.be.button(ui_name=self.els['button rename_map'], section=map_btns_sec)
        btn_rnm_map.click(1)
        
        self.step.genStep('Verify a window of "Rename NAT Map" is popped out.')
        assert_true(self.tg.be.text(ui_name=self.els['text rename_nat_map']).is_displayed())
        
        self.step.genStep('Verify input box of "Map Name" is showed.')
        ipb_name = self.tg.be.inputbox(ui_name=self.els['inputbox map_name'], section=self.els['text rename_nat_map'])
        assert_true(ipb_name.is_displayed())
        
        self.step.genStep('Verify buttons "Rename" and "Cancel" is showed, and "Rename" is disabled, "Cancel" is enabled.')
        btn_rnm = self.tg.be.button(ui_name=self.els['button rename'], section=self.els['text rename_nat_map'])
        btn_cancel = self.tg.be.button(ui_name=self.els['button cancel'], section=self.els['text rename_nat_map'])
        assert_true(btn_rnm.is_displayed() and (not btn_rnm.is_enabled()))
        assert_true(btn_cancel.is_displayed() and btn_cancel.is_enabled())
        
        self.step.genStep('Input a random string for the name.')
        name2 = genRandomChar('alphabet', 7)
        ipb_name.set(name2)
        
        self.step.genStep('Verify buttons "Rename"  and "Cancel" are all enabled.')
        assert_true(btn_rnm.is_displayed() and btn_rnm.is_enabled())
        assert_true(btn_cancel.is_displayed() and btn_cancel.is_enabled())
        
        self.step.genStep('Input a name and click add.')
        ipb_name.set(name2)
        btn_rnm.click(1)
        
        self.step.genStep('Verify new map is updated into web page.')
        assert_equal(map_slt.value, name2)
        assert_false(name1 in map_slt.options)
        
        self.step.genStep('Apply all above setting to all appliances.')
        DynaTreeGms().select(self.tg.be.el['gms_tree']['link tree_root'])
        self.tg.applyTemp(self.els['link tn_nat'])
        
        self.step.genStep('Verify all the setting is applied to appliance throught checking rest URL.')
        self.gms_window = Sel().getCurrentWindow()
        self.app_window = Sel().openNewWindow()
        Sel().switchWindow(self.app_window)
        assert_true(LoginAp().login())
        natap = NatAp()
        app1_name = natap.getActiveMapNameFromRest()
        app2_name = natap.getActiveMapNameFromRest('yes')
        assert_equal(app1_name, name2)
        assert_equal(app2_name, name2)
        Sel().switchWindow(self.gms_window)
        
        self.step.genStep('Click button to delete map.')
        self.tg.be.icon(attr=self.els['icon adv_btn'], section=ctn_sec).click()
        btn_del_map = self.tg.be.button(ui_name=self.els['button del_map'], section=map_btns_sec)
        btn_del_map.click(1)
        
        self.step.genStep('Verify a window of "Delete NAT Map" is popped out.')
        assert_true(self.tg.be.text(ui_name=self.els['text del_nat_map']).is_displayed())
        
        self.step.genStep('Verify buttons "Delete" and "Cancel" are showed and enabled.')
        btn_del = self.tg.be.button(ui_name=self.els['button delete'], section=self.els['text del_nat_map'])
        btn_cancel = self.tg.be.button(ui_name=self.els['button cancel'], section=self.els['text del_nat_map'])
        assert_true(btn_del.is_displayed() and btn_del.is_enabled())
        assert_true(btn_cancel.is_displayed() and btn_cancel.is_enabled())
        
        self.step.genStep('Click "Delete Map" button and confirm it.')
        btn_del.click(0.5)
        
        self.step.genStep('Verify new map is deleted from web page.')
        assert_false(name2 in self.tg.be.select(section=map_btns_sec).options)
        
        self.step.genStep('Set current map as active map and apply to all appliances.')
        self.tg.be.checkbox(ui_name=self.els['checkbox active_map'], section=map_btns_sec, axes='preceding-sibling').set(True)
        self.tg.applyTemp(self.els['link tn_nat'])
        
        self.step.genStep('Verify all the setting is applied to appliance throught checking rest URL.')
        app1_name = natap.getActiveMapNameFromRest()
        app2_name = natap.getActiveMapNameFromRest('yes')
        assert_equal(app1_name, org_map)
        assert_equal(app2_name, org_map)
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.gms_window)
            self.tg.delTempGroup()
            self.tg.applyTemp(self.els['link tn_nat'])
            LogoutGms().logout()
            Sel().switchWindow(self.app_window)
            LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
