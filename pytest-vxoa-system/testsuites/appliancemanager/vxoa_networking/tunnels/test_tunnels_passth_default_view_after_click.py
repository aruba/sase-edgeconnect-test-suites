import pytest
from api.common.apmgm_dependency import *
from selenium.webdriver.common.keys import Keys

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.test_tunnels_passth_default_view_after_click
]
class TestTunnelsPassthDefaultViewAfterClick(unittest.TestCase):
    """
    Check the default view of tunnel-passthough page after click add tunnel
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfTunnels(False)
        
    def getAvailableDropDownValues(self, drop_down_list):
        ddl = drop_down_list.loc
        values = []
        i = 0
        while True:
            ddl.send_keys(Keys.ARROW_DOWN)
            values.append(drop_down_list.value)
            if len(values) != 1 and values[0] == values[-1]:
                break
            i += 1
            if i == 5:
                break
        ddl.send_keys(Keys.ENTER)
        return values[:-1]

    def test_tunnels_passth_default_view_after_click(self):
        self.sp1 = ApMgmGlobals.getAppliance()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        local_ip = self.tb_para["SP1_APPIP"]
        #local_i = self.tb_para['SP3_APPIP']
        
        self.page.be.button(ui_name=self.page.el['button def_pt']).click(3)
        self.page.be.button(ui_name=self.page.el['button def_add_tunnel']).click(5)
        self.el_section=self.page.be.icon(attr=self.page.el['icon whole_page'],ignore_hidden=True).xpath
        self.exp_btn_status = {self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section):True,self.page.be.button(ui_name=self.page.el['button cancel'],section=self.el_section):True}

        self.step.genStep("verify the elments for inputbox,button,select,text")
        for key,val in self.page.be.dict_filter(self.page.el,['button g_','select g_','text g_','inputbox g_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section)
            assert_true(tgt_el.is_displayed())
            if val in self.exp_btn_status and tgt_el.type == 'button':
                self.step.genInfo("Verify '{0}' is {1}.".format(val,"enabled" if self.exp_btn_status[val] else "disabled"))
                assert_true(tgt_el.is_enabled() == self.exp_btn_status[val])

        assert_equal(self.page.be.select(ui_name=self.page.el['select g_mode'],section=self.el_section).options,self.drive_data['pt_mode'])
        assert_equal(self.page.be.select(ui_name=self.page.el['select g_admin'],section=self.el_section,num=2).options,self.drive_data['admin'])
        assert_equal(self.page.be.select(ui_name=self.page.el['select g_nat'],section=self.el_section,num=3).options,self.drive_data['nat'])

        self.step.genStep("verify the local ip ")
        ip_set = self.page.be.inputbox(ui_name=self.page.el['inputbox g_local'],section=self.el_section,num=2)
        ip_values = self.getAvailableDropDownValues(ip_set)
        self.step.genInfo("get the data:%s" % ip_values)
        assert_true(local_ip in ip_values)
        #assert_true(local_i in ip_values)
        
        self.step.genStep("verify other elemetns")
        self.page.be.select(ui_name=self.page.el['select g_mode'],section=self.el_section).set(self.drive_data['pt_mode'][2])
        self.page.be.button(ui_name=self.page.el['button i_ike'],section=self.el_section).is_displayed()
        self.page.be.button(ui_name=self.page.el['button p_ipsec'],section=self.el_section).is_displayed()
        self.page.be.button(ui_name=self.page.el['button i_ike'],section=self.el_section).is_enabled()
        self.page.be.button(ui_name=self.page.el['button i_ike'],section=self.el_section).is_enabled()
        
        self.page.be.button(ui_name=self.page.el['button i_ike'],section=self.el_section).click(1)
        for i,j in self.page.be.dict_filter(self.page.el,['button i_','select i_','text i_','inputbox i_']).items():
            self.step.genInfo("Verify '%s' is displayed." % j)
            target_i = self.page.be.auto_detect(element_type=i, ui_name=j, section=self.el_section)
            assert_true(target_i.is_displayed())
            
        assert_true(assertRecordsEqual(self.page.be.select(ui_name=self.page.el['select i_alg'],section=self.el_section).options,self.drive_data['authent']))
        assert_true(assertRecordsEqual(self.page.be.select(ui_name=self.page.el['select i_en'],section=self.el_section,num=2).options,self.drive_data['encry']))
        assert_true(assertRecordsEqual(self.page.be.select(ui_name=self.page.el['select i_diff'],section=self.el_section,num=3).options,self.drive_data['diff_group']))
        assert_true(assertRecordsEqual(self.page.be.select(ui_name=self.page.el['select i_phase'],section=self.el_section,num=5).options,self.drive_data['phase']))
        assert_true(assertRecordsEqual(self.page.be.select(section=self.page.el['inputbox i_ident'],ignore_hidden=True).options,self.drive_data['ike']))
        
        self.page.be.button(ui_name=self.page.el['button p_ipsec'],section=self.el_section).click(1)
        for t,q in self.page.be.dict_filter(self.page.el,['button p_','select p_','text p_','inputbox p_']).items():
            self.step.genInfo("Verify '%s' is displayed." % q)
            ipsec_elemnt = self.page.be.auto_detect(element_type=t, ui_name=q, section=self.el_section,ignore_hidden=True)
            assert_true(ipsec_elemnt.is_displayed())
            
        assert_true(assertRecordsEqual(self.page.be.select(ui_name=self.page.el['select p_alg'],section=self.el_section,ignore_hidden=True).options,self.drive_data['authent']))
        assert_true(assertRecordsEqual(self.page.be.select(ui_name=self.page.el['select p_enc'],section=self.el_section,num=2,ignore_hidden=True).options,self.drive_data['ipsec_encry']))

        assert_true(assertRecordsEqual(self.page.be.select(ui_name=self.page.el['select p_perfect'],section=self.page.el['text p_ipsec'],ignore_hidden=True).options,self.drive_data['perfect_group']))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
        
        
        
        
        
        
        
