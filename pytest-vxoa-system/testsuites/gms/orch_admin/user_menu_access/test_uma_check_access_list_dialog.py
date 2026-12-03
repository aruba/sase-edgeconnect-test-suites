import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.user_menu_access,
    pytest.mark.test_UmaCheckAccessListDialog
]

class TestUmaCheckAccessListDialog(unittest.TestCase):
    """
    Verify all the elements in dialog of configuring access list are diaplayed and enabled.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_UmaCheckAccessListDialog(self):
        self.step.genStep("Open dialog of user menu access.")
        uma = Uma()
        menu = Menu()
        menu.open(uma.menu_nav[0],uma.menu_nav[1])
        
        self.step.genStep('Click "Add" button for adding a new menu access list.')
        dlg_sec = uma.be.icon(attr=uma.el['icon main_dialog'], attr_partial=False).xpath
        btn_add = uma.be.button(ui_name=uma.el['button def_add'], section=dlg_sec)
        btn_add.click(1.5)
        
        self.step.genStep('Verify dialog of configuring access list is showed.')
        bdc = uma.be.icon(attr=uma.el['icon body_dlg_cal'], attr_partial=False)
        assert_true(bdc.is_displayed())
        bdc_sec = bdc.xpath
        
        self.step.genStep('Verify title "%s" is displayed and enabled.' % uma.el['text cal_title'])
        cal_title = uma.be.text(ui_name=uma.el['text cal_title'], section=bdc_sec)
        assert_true(cal_title.is_displayed() and cal_title.is_enabled())
        
        self.step.genStep('Verify description for the dialog "%s" is displayed and enabled.' % uma.el['text cal_des'])
        cal_des = uma.be.text(ui_name=uma.el['text cal_des'], section=bdc_sec)
        assert_true(cal_des.is_displayed() and cal_des.is_enabled())
        
        self.step.genStep('Verify input box "%s" is displayed and enabled.' % uma.el['inputbox name'])
        ipb_name = uma.be.inputbox(ui_name=uma.el['inputbox name'], section=bdc_sec)
        assert_true(ipb_name.is_displayed() and ipb_name.is_enabled())
        
        self.step.genStep('Verify button "%s" is displayed and enabled.' % uma.el['button cal_select'])
        btn_sel = uma.be.button(ui_name=uma.el['button cal_select'], section=bdc_sec)
        assert_true(btn_sel.is_displayed() and btn_sel.is_enabled())
        
        self.step.genStep('Verify button "%s" is displayed and enabled.' % uma.el['button cal_unselect'])
        btn_unsel = uma.be.button(ui_name=uma.el['button cal_unselect'], section=bdc_sec)
        assert_true(btn_unsel.is_displayed() and btn_unsel.is_enabled())
        
        self.step.genStep('Verify button "%s" is displayed and enabled.' % uma.el['button cal_ok'])
        btn_ok = uma.be.button(ui_name=uma.el['button cal_ok'], section=bdc_sec)
        assert_true(btn_ok.is_displayed() and btn_ok.is_enabled())
        
        self.step.genStep('Verify button "%s" is displayed and enabled.' % uma.el['button cal_cancel'])
        btn_cancel = uma.be.button(ui_name=uma.el['button cal_cancel'], section=bdc_sec)
        assert_true(btn_cancel.is_displayed() and btn_cancel.is_enabled())
        
        menu_tree = {uma.be.el['gms_main_menu']['link monitoring']:[uma.el['icon mon_sec'], uma.el['text mon_sec'], [uma.el['text cal_summary'],7], [uma.el['text cal_bd'],14], [uma.el['text cal_tunnels'],17], [uma.el['text cal_tunnel_health'],9]], 
                     uma.be.el['gms_main_menu']['link configuration']:[uma.el['icon conf_sec'], uma.el['text conf_sec'], [uma.el['text cal_overlays'],13], [uma.el['text cal_tn'],14], [uma.el['text cal_policies'],13]],
                     uma.be.el['gms_main_menu']['link administration']:[uma.el['icon admin_sec'], uma.el['text admin_sec'], [uma.el['text cal_general'],10], [uma.el['text cal_software'],8], [uma.el['text cal_tools'],10]],
                     uma.be.el['gms_main_menu']['link gms_administration']:[uma.el['icon orche_sec'], uma.el['text orche_sec'], [uma.el['text cal_os'],11], [uma.el['text cal_ss'],13]],
                     uma.be.el['gms_main_menu']['link support']:[uma.el['icon support_sec'], uma.el['text support_sec'], [uma.el['text cal_ta'],2], [uma.el['text cal_ud'],3], [uma.el['text cal_reporting'],8]]
                    }
        for key in menu_tree:
            self.step.genStep('Verify main menu "%s" is dispalyed and enabled.' % key)
            main_menu = uma.be.button(ui_name=key, section=bdc_sec)
            assert_true(btn_cancel.is_displayed() and btn_cancel.is_enabled())
            self.step.genStep('Click menu "%s".' % key)
            main_menu.click()
            self.step.genStep('Verify text in section "%s" is right.' % key)
            real_text = uma.be.icon(attr=menu_tree[key][0]).text.split('\n')
            exp_text = menu_tree[key][1].split('\\n')
            assert_equal(real_text, exp_text)
            for sub_sec in menu_tree[key][2:]:
                for index in range(sub_sec[1]):
                    self.step.genStep('Verify checkbox of %sth in menu "%s" is displayed and enabled.' % (index+1, sub_sec[0]))
                    ckb_elt = uma.be.checkbox(num=index+1, section=sub_sec[0])
                    assert_true(ckb_elt.is_displayed() and ckb_elt.is_enabled())
                    self.step.genStep('Verify this checkbox is unselected.')
                    assert_false(ckb_elt.value)
                    self.step.genStep('Verify this checkbox can be selected.')
                    ckb_elt.set(True)
                    time.sleep(1)
                    assert_true(ckb_elt.value)
                    
        btn_cancel.click(0.5)
        uma.be.button(ui_name=uma.el['button def_close'], section=dlg_sec).click(0.5)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
