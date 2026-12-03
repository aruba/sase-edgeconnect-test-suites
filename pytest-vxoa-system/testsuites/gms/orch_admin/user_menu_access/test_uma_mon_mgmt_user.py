import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.user_menu_access,
    pytest.mark.test_UmaMonMgmtUser
]

class TestUmaMonMgmtUser(unittest.TestCase):
    """
    Verify the function of user menu access works well for monuser and mgmtuser.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_UmaMonMgmtUser(self):
        self.step.genStep("Open dialog of user menu access.")
        self.uma = uma = Uma()
        self.menu = menu = Menu()
        menu.open(uma.menu_nav[0],uma.menu_nav[1])
        
        self.step.genStep('Click "Add" button for adding a new menu access.')
        self.dlg_sec = dlg_sec = uma.be.icon(attr=uma.el['icon main_dialog'], attr_partial=False).xpath
        btn_add = uma.be.button(ui_name=uma.el['button def_add'], section=dlg_sec)
        btn_add.click(1)
        
        self.step.genStep('Input name for new access.')
        bdc = uma.be.icon(attr=uma.el['icon body_dlg_cal'], attr_partial=False)
        bdc_sec = bdc.xpath
        name1 = genRandomChar('alphabet',6)
        uma.be.inputbox(ui_name=uma.el['inputbox name'], section=bdc_sec).set(name1)
        mon_subs = uma.el['text mon_sec'].split('\\n')
        conf_subs = uma.el['text conf_sec'].split('\\n')
        admin_subs = uma.el['text admin_sec'].split('\\n')
        orche_subs = uma.el['text orche_sec'].split('\\n')
        sup_subs = uma.el['text support_sec'].split('\\n')
        self.step.genStep('Configure menu access of "%s" randomly.' % name1)
        menu_tree = {uma.be.el['gms_main_menu']['link monitoring']:[[uma.el['text cal_summary'],7, mon_subs[1:5]+mon_subs[6:9]], [uma.el['text cal_bd'],14, mon_subs[11:17] + mon_subs[18:21] + mon_subs[22:26]+[mon_subs[27]]], [uma.el['text cal_tunnels'],17, mon_subs[30:37]+mon_subs[38:42]+mon_subs[43:46]+mon_subs[47:50]], [uma.el['text cal_tunnel_health'], 9, mon_subs[52:54]+mon_subs[55:57]+mon_subs[58:60]+mon_subs[61:63]+[mon_subs[64]]]], 
                     uma.be.el['gms_main_menu']['link configuration']:[[uma.el['text cal_overlays'],13, conf_subs[2:8]+conf_subs[9:11]+conf_subs[12:14]+conf_subs[15:18]], [uma.el['text cal_tn'],14, conf_subs[19:20]+conf_subs[21:26]+conf_subs[27:29]+conf_subs[30:32]+conf_subs[33:37]], [uma.el['text cal_policies'],13, conf_subs[38:43]+[conf_subs[44]]+[conf_subs[46]]+conf_subs[48:52]+conf_subs[53:55]]],
                     uma.be.el['gms_main_menu']['link administration']:[[uma.el['text cal_general'],10, admin_subs[2:4]+admin_subs[5:13]], [uma.el['text cal_software'],7,admin_subs[15:18]+admin_subs[19:22]+admin_subs[23:24]], [uma.el['text cal_tools'],10,admin_subs[26:32]+admin_subs[33:35]+admin_subs[36:38]]],
                     uma.be.el['gms_main_menu']['link gms_administration']:[[uma.el['text cal_os'],11,orche_subs[2:6]+orche_subs[7:10]+orche_subs[11:13]+orche_subs[14:16]], [uma.el['text cal_ss'],13,orche_subs[18:21]+orche_subs[22:24]+orche_subs[25:33]]],
                     uma.be.el['gms_main_menu']['link support']:[[uma.el['text cal_ta'],2,sup_subs[1:3]], [uma.el['text cal_ud'],3,sup_subs[4:7]], [uma.el['text cal_reporting'],8,sup_subs[8:16]]]
                    }
        name1_cfg = {} 
        for key in menu_tree:
            main_slt = random.choice([True, False])
            name1_cfg[key] = [main_slt]
            wh_slt = False
            if main_slt:
                uma.be.button(ui_name=key, section=bdc_sec).click()
                for sub_menu in menu_tree[key]:
                    subs_slt = []
                    for index in range(sub_menu[1]):
                        sub_slt = False if sub_menu[0] == uma.el['text cal_summary'] and index == 2 else random.choice([True, False])
                        subs_slt.append([sub_menu[2][index],sub_slt])
                        if sub_slt:
                            self.step.genInfo('Set %s_th checkbox in menu "%s" as true.' % (index+1, sub_menu[0]))
                            uma.be.checkbox(num=index+1, section=sub_menu[0]).set(True)
                            wh_slt = True
                            time.sleep(1)
                    name1_cfg[key].append([sub_menu[0], subs_slt])
                if not wh_slt:
                    name1_cfg[key][0] = False
        mkeys = list(name1_cfg.keys())
        if not name1_cfg[mkeys[0]][0] and not name1_cfg[mkeys[1]][0] and not name1_cfg[mkeys[2]][0] and not name1_cfg[mkeys[3]][0] and not name1_cfg[mkeys[4]][0]:
            for key in mkeys:
                name1_cfg[key][0] = True
            
        uma.be.button(ui_name=uma.el['button cal_ok'], section=bdc_sec).click(0.6)
        
        self.step.genStep('Add another menu access.')
        btn_add.click(2)
        name2 = genRandomChar('alphabet',6)
        uma.be.inputbox(ui_name=uma.el['inputbox name'], section=bdc_sec).set(name2)
        
        self.step.genStep('Configure menu access of "%s" randomly.' % name2)
        name2_cfg = {}
        for key in menu_tree:
            main_slt = random.choice([True, False])
            name2_cfg[key] = [main_slt]
            wh_slt = False
            if main_slt:
                uma.be.button(ui_name=key, section=bdc_sec).click()
                for sub_menu in menu_tree[key]:
                    subs_slt = []
                    for index in range(sub_menu[1]):
                        sub_slt = random.choice([True, False])
                        subs_slt.append([sub_menu[2][index],sub_slt])
                        if sub_slt:
                            self.step.genInfo('Set %s_th checkbox in menu "%s" as true.' % (index+1, sub_menu[0]))
                            uma.be.checkbox(num=index+1, section=sub_menu[0]).set(True)
                            wh_slt = True
                            time.sleep(1)
                    name2_cfg[key].append([sub_menu[0], subs_slt])
                if not wh_slt:
                    name2_cfg[key][0] = False
        if not name2_cfg[mkeys[0]][0] and not name2_cfg[mkeys[1]][0] and not name2_cfg[mkeys[2]][0] and not name2_cfg[mkeys[3]][0] and not name2_cfg[mkeys[4]][0]:
            for key in mkeys:
                name2_cfg[key][0] = True
        uma.be.button(ui_name=uma.el['button cal_ok'], section=bdc_sec).click(3)
        
        mon_name = mon_pwd = uma.be.el['initialization']['text mon_user']
        mgmt_name = mgmt_pwd = uma.be.el['initialization']['text mgmt_user']
        self.step.genStep('Assign menu access "%s" to user "%s".' % (name1, mgmt_name))
        btn_add_user = uma.be.button(ui_name=uma.el['button def_add_user'], section=dlg_sec)
        btn_add_user.click(0.5)
        uma.tb.set(value=[mgmt_name, name1])
        
        rdm_user = genRandomChar('alphabet',6)
        self.step.genStep('Assign menu access "%s" to user "%s".' % (name2, rdm_user))
        btn_add_user.click(0.5)
        uma.tb.set(value=[rdm_user, name2])
        
        self.step.genStep('Assign menu access "%s" to default monitor user.' % name2)
        uma.be.select(ui_name=uma.el['select def_dmum'], section=dlg_sec).set(name2)
        
        self.step.genStep('Click save and verify successful message is shown.')
        uma.be.button(ui_name=uma.el['button def_save'], section=dlg_sec).click(0.6)
        assert_true(uma.be.text(ui_name=uma.el['text uma_save_ok']).is_displayed())
        uma.be.button(ui_name=uma.el['button def_close'], section=dlg_sec).click(1)
        
        self.step.genStep('Logout and relogin using user "%s".' % mon_name)
        Logout().logout()
        assert_true(Login().login(mon_name,mon_pwd))
        
        self.step.genStep('Verify the menu tree for this user is right.')
        time.sleep(5)
        for key in menu_tree:
            assert_equal(name2_cfg[key][0], uma.be.link(ui_name=key).is_displayed())
            if name2_cfg[key][0]:
                uma.be.link(ui_name=key).click()
                time.sleep(2)
                for item in name2_cfg[key][1:]:
                    sec_menus = {}
                    for menu_slt in item[1]:
                        if menu_slt[0] in list(sec_menus.keys()):
                            sec_menus[menu_slt[0]] += 1
                        else:
                            sec_menus[menu_slt[0]] = 1
                        self.step.genInfo('menu_slt[1]:%s. menu_slt[0]:%s. sec_menus[menu_slt[0]]:%s. item[0]:%s' %(menu_slt[1],menu_slt[0],sec_menus[menu_slt[0]],item[0]))
                        assert_equal(menu_slt[1], uma.be.link(ui_name=menu_slt[0], num=sec_menus[menu_slt[0]], section=item[0]).is_displayed())
                time.sleep(0.5)
                        
        
        self.step.genStep('Logout and relogin using user "%s".' % mgmt_name)
        Logout().logout()
        assert_true(Login().login(mgmt_name,mgmt_pwd))
        
        self.step.genStep('Verify the menu tree for this user is right.')
        time.sleep(5)
        for key in menu_tree:
            assert_equal(name1_cfg[key][0], uma.be.link(ui_name=key).is_displayed())
            if name1_cfg[key][0]:
                uma.be.link(ui_name=key).click()
                time.sleep(2)
                for item in name1_cfg[key][1:]:
                    sec_menus = {}
                    for menu_slt in item[1]:
                        if menu_slt[0] in list(sec_menus.keys()):
                            sec_menus[menu_slt[0]] += 1
                        else:
                            sec_menus[menu_slt[0]] = 1
                        self.step.genInfo('menu_slt[1]:%s. menu_slt[0]:%s. sec_menus[menu_slt[0]]:%s. item[0]:%s' %(menu_slt[1],menu_slt[0],sec_menus[menu_slt[0]],item[0]))
                        assert_equal(menu_slt[1], uma.be.link(ui_name=menu_slt[0], num=sec_menus[menu_slt[0]], section=item[0]).is_displayed())
                time.sleep(0.5)
        
    def tearDown(self):
        try:
            self.step.genStep('Restore configuration of menu accesses.')
            Logout().logout()
            Login().login()
            self.menu.open(self.uma.menu_nav[0],self.uma.menu_nav[1])
            self.uma.tb.delete()
            btn_del = self.uma.be.button(ui_name=self.uma.el['button def_del'], section=self.dlg_sec)
            while btn_del.is_enabled():
                btn_del.click(1.5)
                self.uma.be.button(ui_name=self.uma.el['button def_del'], section=self.uma.el['text dmc_title']).click(0.6)
            self.uma.be.button(ui_name=self.uma.el['button def_close'], section=self.dlg_sec).click(1)
            Logout().logout()
            
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
