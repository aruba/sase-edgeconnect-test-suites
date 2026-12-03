import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_overlayname_add_del_rename_move,
    pytest.mark.sanity_test
]
class TestBusinessIntentOverlaysAddDelRenameMove(unittest.TestCase):
    """
    Verify Overlay Name can be added, Renamed, deleted, move up, move down
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.ao = ApplyOverlays()
        self.tl = self.ao.be.el['gms_tree']
        self.report = BusinessIntentOverlaysTab()
        
    def test_businessIntentOverlaysAddDelRenameMove(self):
        self.step.genStep('Open the page Business Intent Overlays directly.')
        gms_menu = Menu()
        gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(3)
        
        self.step.genStep("Add a new overlay name.")
        self.report.be.link(ui_name=self.report.el['link def_add_name'], section=self.report.el['section over_section']).click()
        overlay_name = genRandomChar(str_type = "alphabet",length=6)
        self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text text_create_overlay']).set(overlay_name)
        self.report.be.button(ui_name=self.report.el['button add_overlay_name'], section=self.report.el['text text_create_overlay']).click()
        time.sleep(3)
        self.step.genStep("Verify the new overlay name has been added in UI")
        overlay_name_value = self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text text_create_overlay']).value
        assert_true(overlay_name in overlay_name_value)
        
        self.step.genStep("Verify the new overlay name has been added in Rest")
        rest_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo("rest_data === %s" %rest_data)
        overlay_name_rest = [x['name'] for x in rest_data]
        self.step.genInfo("overlay_name_rest === %s" %overlay_name_rest)
        assert_true(overlay_name in overlay_name_rest)
        
        self.step.genStep("Set the overlay name is spec_char, verify the message: '%s'."%self.report.el['text invalid_overlay_name'])
        self.report.be.link(ui_name=self.report.el['link def_add_name'], section=self.report.el['section over_section']).click()
        overlay_name = genRandomChar(str_type = "spec_char",length=6)
        self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text text_create_overlay']).set(overlay_name)
        self.report.be.button(ui_name=self.report.el['button add_overlay_name'], section=self.report.el['text text_create_overlay']).click()
        self.report.be.text(ui_name=self.report.el['text invalid_overlay_name']).is_displayed()
        self.report.be.button(ui_name=self.report.el['button cancel_overlay_name'], section=self.report.el['text text_create_overlay']).click()
        
        self.step.genStep("Rename a new overlay name.")
        self.report.be.link(ui_name=self.report.el['link def_rename_name'], section=self.report.el['section over_section']).click()
        overlay_name_2 = genRandomChar(str_type = "alphabet",length=6)
        self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text text_rename_overlay']).set(overlay_name_2)
        time.sleep(3)
        self.report.be.button(ui_name=self.report.el['button rename_overlay_name'], section=self.report.el['text text_rename_overlay']).click(3)
        self.report.be.checkbox(ui_name=self.drive_data['wan_labels'][0], section=self.report.el['text def_primary']).set(True)

        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic'], section=self.report.el['text def_match_traffic']).click()
        overlays_lan_list_1 = self.report.be.icon(attr=self.report.el['icon match_traffic']).text
        overlays_lan_list = overlays_lan_list_1.split('\n')
        match_traffic_value = random.choice(overlays_lan_list)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic'], section=self.report.el['text def_match_traffic']).set(match_traffic_value)

        self.report.be.button(ui_name=self.report.el['button def_save'], section=self.report.el['text def_title'], ignore_hidden=True).click()
        
        self.step.genStep("Verify the new overlay name has been updated in UI")
        overlay_name_value = self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text text_rename_overlay']).value
        assert_true(overlay_name_value,overlay_name_2)
        time.sleep(3)

        self.step.genStep("Verify the new overlay name has been updated in Rest")
        rest_data_2 = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo("rest_data_2 === %s" %rest_data_2)
        overlay_name_rest_2 = [x['name'] for x in rest_data_2]
        self.step.genInfo("overlay_name_rest_2 === %s" %overlay_name_rest_2)
        assert_true(overlay_name_2 in overlay_name_rest_2)
        assert_false(overlay_name in overlay_name_rest_2)
        
        self.step.genStep("The overlay name has been used in page 'Apply Overlays', can't be deleted in page 'Business Intent Overlays'.")
        gms_menu.open(self.ao.menu_nav[0], self.ao.menu_nav[1])
        self.tree.select(self.tl['link tree_root'])
        self.ao.be.checkbox(ui_name=overlay_name_2,section=self.ao.be.icon(attr=self.ao.el['icon app_remove']).xpath).set(True)
        time.sleep(3)
        self.ao.be.button(ui_name=self.ao.el['button apply'],section=self.ao.be.icon(attr=self.ao.el['icon app_remove'])).click(1)
        self.ao.be.button(ui_name=self.ao.el['button apply'],section=self.ao.be.icon(attr=self.ao.el['icon sub_app'],ignore_hidden=True).xpath).click(1)
        self.ao.waitWaitingDialogInvisiable()

        gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(3)
        self.report.be.link(ui_name=self.report.el['link def_del_name'], section=self.report.el['section over_section']).click()
        self.report.be.link(ui_name=self.report.el['link go_to_apply_overlays'], section=self.report.be.icon(attr=self.report.el['icon overlayinuse'])).click()
        
        self.ao.be.checkbox(ui_name=overlay_name_2,section=self.ao.be.icon(attr=self.ao.el['icon app_remove']).xpath,num=2).set(True)
        time.sleep(3)
        self.ao.be.button(ui_name=self.ao.el['button apply'],section=self.ao.be.icon(attr=self.ao.el['icon app_remove'])).click(1)
        self.ao.be.button(ui_name=self.ao.el['button apply'],section=self.ao.be.icon(attr=self.ao.el['icon sub_app'],ignore_hidden=True).xpath).click(1)
        
        gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(10)
        self.report.be.link(ui_name=self.report.el['link def_del_name'], section=self.report.el['section over_section']).click(2)
        self.report.be.button(ui_name=self.report.el['button delete_overlay_name'], section=self.report.el['text text_delete_overlay']).click()
        self.report.be.button(ui_name=self.report.el['button def_save'], section=self.report.el['text def_title'], ignore_hidden=True).click()
        
        self.step.genStep("Verify the overlay name has been deleted in UI")
        overlay_name_value = self.report.be.select(ui_name=self.report.el['select overlays']).options
        assert_false(overlay_name_value,overlay_name_2)
        
        self.step.genStep("Verify the new overlay name has been deleted in Rest")
        rest_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo("rest_data === %s" %rest_data)
        overlay_name_rest = ""
        if rest_data != []:
            overlay_name_rest = [x['name'] for x in rest_data]
        assert_false(overlay_name_2 in overlay_name_rest)
        
        self.step.genStep("Verify the key of move up and move down can work well")
        time.sleep(3)
        overlay_move_list = ["11111","22222"]
        for i in range(0,len(overlay_move_list)):
            self.report.be.link(ui_name=self.report.el['link def_add_name'], section=self.report.el['section over_section']).click()
            self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text text_create_overlay']).set(overlay_move_list[i])
            self.report.be.button(ui_name=self.report.el['button add_overlay_name'], section=self.report.el['text text_create_overlay']).click()
            time.sleep(10)
        
        self.report.be.icon(attr=self.report.el['icon move_up']).click(1)
        overlays_name_up = self.report.be.select(ui_name=self.report.el['select overlays']).options
        assert_true(overlays_name_up,[overlay_move_list[1],overlay_move_list[0]])
        
        self.report.be.icon(attr=self.report.el['icon move_down']).click(1)
        overlays_name_down = self.report.be.select(ui_name=self.report.el['select overlays']).options
        assert_true(overlays_name_down,overlay_move_list)
        
        for i in overlay_move_list:
            self.report.be.link(ui_name=self.report.el['link def_del_name'], section=self.report.el['text def_overly_name']).click()
            self.report.be.button(ui_name=self.report.el['button delete'], section=self.report.el['text con_overlay_dele']).click()
        self.report.be.button(ui_name=self.report.el['button def_save'], section=self.report.el['text def_title'], ignore_hidden=True).click()
        
    def tearDown(self):
        try:
            overlays_name_list = self.report.be.select(ui_name=self.report.el['select overlays']).options
            if overlays_name_list != []:
                for i in overlays_name_list:
                    self.report.be.link(ui_name=self.report.el['link def_del_name'], section=self.report.el['text def_overly_name']).click()
                    self.report.be.button(ui_name=self.report.el['button delete'], section=self.report.el['text con_overlay_dele']).click()
                self.report.be.button(ui_name=self.report.el['button def_save'], section=self.report.el['text def_title'], ignore_hidden=True).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
