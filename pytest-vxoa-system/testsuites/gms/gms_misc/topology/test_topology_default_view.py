import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.topology,
    pytest.mark.test_topology_default_view,
    pytest.mark.sanity_test
]
class TestTopologyDefaultView(unittest.TestCase):
    """
    Verify Topology tab default view
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = Topology()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_TopologyDefaultView(self):
        self.step.genStep("verify the system name under topology")
    
        self.sp1 = ApMgmGlobals.getAppliance()
        self.sp2 = ApMgmGlobals.getOtherAppliance()
        self.sp1_sess = ApplianceSession(self.sp1)
        self.sp2_sess = ApplianceSession(self.sp2)
        sp1_name = getSystemInfo(self.sp1_sess)["System Name"]
        sp2_name = getSystemInfo(self.sp2_sess)["System Name"]
        
        assert_true(sp1_name in self.report.be.icon(attr=self.report.el['icon topo']).text)
        assert_true(sp2_name in self.report.be.icon(attr=self.report.el['icon topo']).text)
        
        self.sp1_sess.close()
        self.sp2_sess.close()
        
        self.whole_section = self.report.be.icon(attr=self.report.el['icon topo'],ignore_hidden = True).xpath

        self.step.genStep("Verify the button are displayed and image is displayed")
        assert_true(self.report.be.icon(attr=self.report.el['icon zoom_in'],section=self.whole_section).is_displayed())
        assert_true(self.report.be.icon(attr=self.report.el['icon zoom_out'],section=self.whole_section).is_displayed())
        assert_true(self.report.be.icon(attr=self.report.el['icon zoom_reset'],section=self.whole_section).is_displayed())
        assert_true(self.report.be.icon(attr=self.report.el['icon topo_settings_btn'],section=self.whole_section).is_displayed())

        time.sleep(5)
        self.step.genStep("click the image and check the elements")
        self.report.be.icon(attr=self.report.el['icon topo_settings_btn'],section=self.whole_section).click(1)

        self.step.genStep("Verify all elements are displayed.")
        for key,val in list(self.report.be.dict_filter(self.report.el,'def_').items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=self.whole_section).is_displayed())
            
        assert_true(self.report.el['text map_load'] in self.report.be.icon(attr=self.report.el['icon man_upload'],section=self.whole_section).text)
        
        assert_true(self.report.be.select(section = self.report.be.icon(attr=self.report.el['icon top_contain'],section=self.whole_section).xpath).is_displayed())
        
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
