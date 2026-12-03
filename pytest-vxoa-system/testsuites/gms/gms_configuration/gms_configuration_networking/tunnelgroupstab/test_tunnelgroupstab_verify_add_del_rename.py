import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_verify_add_del_rename
]
class TestTunnelGroupstabVerifyAddDelRename(unittest.TestCase):
    """
    Verify add and rename ,delete functions under Tunnel Groups page 
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = TunnelgroupsTab()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole_page'],ignore_hidden = True).xpath
        self.name = genRandomChar('alphabet', 8)
        self.rename = genRandomChar('alphabet', 10)

    def test_TunnelGroupstab_Verify_Add_Del_Rename(self):
        self.step.genStep("before begin to delete the tunnel group if it has")
        self.report.deltunnel()
        
        self.step.genStep("input a valid tunnal group name and add it")
        self.report.be.link(ui_name=self.report.el['link def_add_name'],section=self.el_section).click(1)
        self.report.be.inputbox(ui_name=self.report.el['inputbox tunnel_name'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).set(self.name)
        self.report.be.button(ui_name=self.report.el['button add'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text suc_add_data']).is_displayed())
        
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_only_label'],axes='preceding-sibling',ignore_hidden =True).set(True)

        self.report.be.checkbox(ui_name=self.drive_data['wan_labels'][0],section=self.report.be.icon(attr=self.report.el['icon interface_label'],ignore_hidden=True,attr_partial=False).xpath).set(True)
        self.report.be.button(ui_name=self.report.el['button save'],section=self.el_section).click(2)
       
        self.step.genStep("get the data from restapi and ui")
        rest_data = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
        rest_get = self.report.parseRest(rest_data)
        ui_get_data = self.report.uirest()
        
        self.step.genStep("compare with restapi data and ui data, new name in ui and restapi")
        self.step.genInfo("restapi data: %s, ui data is : %s" %(rest_get,ui_get_data))
        

        assert_true([self.name] in rest_get)
        assert_true([self.name] in ui_get_data)
        assert_equal(rest_get, ui_get_data)
        
        self.step.genStep("rename the tunnel group ")
        self.report.be.link(ui_name=self.report.el['link def_rename'],section=self.el_section).click(1)
        self.report.be.inputbox(ui_name=self.report.el['inputbox tunnel_name'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).set(self.rename)
        self.report.be.button(ui_name=self.report.el['button rename'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text suc_rename_data']).is_displayed())

        self.step.genStep("get the data from restapi and ui")
        rename_data = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
        rename_get = self.report.parseRest(rename_data)
        second_ui = self.report.uirest()
        
        self.step.genStep("compare with restapi data and ui data")
        self.step.genInfo("restapi data: %s, ui data is : %s" %(rename_get,second_ui))
        
        assert_true([self.name] not in rename_get)
        assert_true([self.name] not in second_ui)
        assert_true([self.rename] in rename_get)
        assert_true([self.rename] in second_ui)
        assert_equal(rename_get,second_ui)
        
        self.step.genStep("delete the tunnel group")
        self.report.be.link(ui_name=self.report.el['link def_delete'],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).click(1)
        self.report.be.button(ui_name=self.report.el['button delete'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)

        del_data = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
        del_get = self.report.parseRest(del_data)
        del_ui = self.report.uirest()
        
        self.step.genStep("compare with restapi with 'rename' and ui with 'rename'")
        self.step.genInfo("restapi data: %s, ui data is : %s" %(del_get,del_ui))

        assert_true([self.rename] not in del_get)
        assert_true([self.rename] not in del_ui)
        

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

        
