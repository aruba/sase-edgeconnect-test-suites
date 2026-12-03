import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.dashboardtab,
    pytest.mark.test_dashboardtab_default_view,
    pytest.mark.sanity_test
]
class TestDashboardtabDefaultView(unittest.TestCase):
    """
    Verify Dashboard tab default view
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = DashboardTab()
        self.tab = TabNav()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_DashboardTabDefaultView(self):
        self.el_section = self.report.be.icon(attr=self.report.el['icon dash_tab'],ignore_hidden = True).xpath

        self.step.genStep("Verify all elements are displayed.")
        for key,val in list(self.report.be.dict_filter(self.report.el,'text def_').items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=self.el_section).is_displayed())

        self.step.genStep("verify the appliance number")    
        num = "2"
        assert_equal(self.report.be.icon(attr=self.report.el['icon app_acount'],ignore_hidden = True,num=1).text,num)
            
        self.step.genStep("verify the system name under topology")
        self.sp1 = ApMgmGlobals.getAppliance()
        self.sp2 = ApMgmGlobals.getOtherAppliance()
        self.sp1_sess = ApplianceSession(self.sp1)
        self.sp2_sess = ApplianceSession(self.sp2)
        sp1_name = getSystemInfo(self.sp1_sess)["System Name"]
        sp2_name = getSystemInfo(self.sp2_sess)["System Name"]
        
        assert_true(sp1_name in self.report.be.icon(attr=self.report.el['icon topology']).text)
        assert_true(sp2_name in self.report.be.icon(attr=self.report.el['icon topology']).text)
        
        self.sp1_sess.close()
        self.sp2_sess.close()
        
        self.step.genStep("verify the image is displayed and the checkbox is displayed")
        self.report.open()
        for key,val in list(self.report.be.dict_filter(self.report.el,'checkbox def_').items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=self.el_section).is_displayed())
        assert_true(self.report.be.icon(attr=self.report.el['icon direct_image'],section=self.el_section).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text cus_dash'],section=self.report.be.icon(attr=self.report.el['icon image_area'],ignore_hidden=True).xpath).is_displayed())
    
        self.step.genStep("verify clicking the every text to open new tab, make sure the tab is right tab")
        
        self.report.be.text(ui_name=self.report.el['text def_dashtitle']).click(1)
        now_tab = self.tab.activeTab()
        assert_equal(self.menu.el['link tabs_system_info'],now_tab)
        self.report.be.icon(attr=self.report.el['icon close_bt'],ignore_hidden=True).click(1)
        self.report.be.waitForPageLoad()
        time.sleep(10)

        self.report.be.text(ui_name=self.report.el['text def_topo'],section=self.report.be.icon(attr=self.report.el['icon topo_area'],ignore_hidden = True).xpath).click(1)
        topo_tab = self.tab.activeTab()
        assert_equal(self.menu.el['link tabs_topology'],topo_tab)
        self.report.be.icon(attr=self.report.el['icon close_bt'],ignore_hidden=True).click(1)
        self.report.be.waitForPageLoad()
        time.sleep(10)
        
        self.report.be.text(ui_name=self.report.el['text def_overlay_band'],section=self.report.be.icon(attr=self.report.el['icon overlay_area'],ignore_hidden = True).xpath).click(1)
        overlay_tab = self.tab.activeTab()
        assert_equal(self.report.be.el['gms_tunnel_bandwidth_pie_charts']['text title'],overlay_tab)
        self.report.be.icon(attr=self.report.el['icon close_bt'],ignore_hidden=True).click(1)
        self.report.be.waitForPageLoad()
        time.sleep(10)
        
        self.report.be.text(ui_name=self.report.el['text def_top_talker'],section=self.report.be.icon(attr=self.report.el['icon talk_area'],ignore_hidden = True).xpath).click(1)
        talk_tab = self.tab.activeTab()
        assert_equal(self.report.be.el['gms_top_talkers']['text title'],talk_tab)
        self.report.be.icon(attr=self.report.el['icon close_bt'],ignore_hidden=True).click(1)
        self.report.be.waitForPageLoad()
        time.sleep(10)
        
        self.report.be.text(ui_name=self.report.el['text def_domain'],section=self.report.be.icon(attr=self.report.el['icon domain_area'],ignore_hidden = True).xpath).click(1)
        domain_tab = self.tab.activeTab()
        assert_equal(self.report.be.el['gms_domains']['text title'],domain_tab)
        self.report.be.icon(attr=self.report.el['icon close_bt'],ignore_hidden=True).click(1)
        self.report.be.waitForPageLoad()
        time.sleep(10)
        
        self.report.be.text(ui_name=self.report.el['text def_app_tion'],section=self.report.be.icon(attr=self.report.el['icon app_area'],ignore_hidden = True).xpath).click(1)
        app_tab = self.tab.activeTab()
        assert_equal(self.report.be.el['gms_application_bandwidth']['text title'],app_tab)
        self.report.be.icon(attr=self.report.el['icon close_bt'],ignore_hidden=True).click(1)
        self.report.be.waitForPageLoad()
        time.sleep(10)
        
        self.report.be.text(ui_name=self.report.el['text def_count'],section=self.report.be.icon(attr=self.report.el['icon count_area'],ignore_hidden = True).xpath).click(1)
        count_tab = self.tab.activeTab()
        assert_equal(self.report.be.el['gms_countries']['text title'],count_tab)
        self.report.be.icon(attr=self.report.el['icon close_bt'],ignore_hidden=True).click(1)
        self.report.be.waitForPageLoad()
        time.sleep(10)

        self.report.be.text(ui_name=self.report.el['text def_1hr'],section=self.el_section).click()
        self.report.scrollPage('end')
        
        self.report.be.text(ui_name=self.report.el['text def_health_map'],section=self.report.be.icon(attr=self.report.el['icon health_area'],ignore_hidden = True).xpath).click(1)
        health_tab = self.tab.activeTab()
        assert_equal(self.report.be.el['gms_health_map']['text title'],health_tab)
        self.report.be.icon(attr=self.report.el['icon close_bt'],ignore_hidden=True).click(1)
        self.report.be.waitForPageLoad()
        time.sleep(10)
        
        self.report.be.text(ui_name=self.report.el['text def_1hr'],section=self.el_section).click()
        self.report.scrollPage('end')
        
        self.report.be.text(ui_name=self.report.el['text def_port'],section=self.report.be.icon(attr=self.report.el['icon port_area'],ignore_hidden = True).xpath).click(1)
        port_tab = self.tab.activeTab()
        assert_equal(self.report.be.el['gms_ports']['text title'],port_tab)
        self.report.be.icon(attr=self.report.el['icon close_bt'],ignore_hidden=True).click(1)
        self.report.be.waitForPageLoad()
        time.sleep(10)
        
        self.report.be.text(ui_name=self.report.el['text def_1hr'],section=self.el_section).click()
        self.report.scrollPage('end')
      
        self.report.be.text(ui_name=self.report.el['text def_loss'],section=self.report.be.icon(attr=self.report.el['icon loss_area'],ignore_hidden = True).xpath).click(1)
        loss_tab = self.tab.activeTab()
        assert_equal(self.report.be.el['gms_loss']['text title'],loss_tab)
        self.report.be.icon(attr=self.report.el['icon close_bt'],ignore_hidden=True).click(1)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
