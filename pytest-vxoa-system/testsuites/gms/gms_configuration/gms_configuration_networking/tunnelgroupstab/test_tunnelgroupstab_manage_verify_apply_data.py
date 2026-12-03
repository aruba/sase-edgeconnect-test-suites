import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_manage_verify_apply_data,
    pytest.mark.sanity_test
]
class TestTunnelGroupstabManageVerifyApplyData(unittest.TestCase):
    """
    Verify apply special data process under "manage and appliance tunnel group page"
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = TunnelgroupsTab()
        self.page = TunnelgroupsTab(False)
        self.tree = DynaTree()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole_page'],ignore_hidden = True).xpath
        self.name = genRandomChar('alphabet', 8)
        self.app = ApMgmGlobals.getAppliance()

    def add_tunnel(self):
        self.step.genStep("input a valid tunnal group name and add it")
        self.report.be.link(ui_name=self.report.el['link def_add_name'],section=self.el_section).click(1)
        self.report.be.inputbox(ui_name=self.report.el['inputbox tunnel_name'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).set(self.name)
        self.report.be.button(ui_name=self.report.el['button add'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text suc_add_data']).is_displayed())

    def test_TunnelGroupstab_Manage_Verify_Apply_Data(self):
        time.sleep(3)
        self.step.genStep("before begin to delete the tunnel group if it has")
        self.report.deltunnel()
        self.add_tunnel()
        
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_only_label'],axes='preceding-sibling',ignore_hidden =True).set(True)
        self.report.be.checkbox(ui_name=self.drive_data['wan_labels'][0],section=self.report.be.icon(attr=self.report.el['icon interface_label'],ignore_hidden=True,attr_partial=False).xpath).set(True)
        self.report.be.checkbox(ui_name=self.report.el['checkbox def_con_interface'],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).set(False)
        self.report.be.button(ui_name=self.report.el['button save'],section=self.el_section).click(2)
        
        self.step.genStep("click manage appliance and tunnel group and apply it")
        self.report.be.link(ui_name=self.report.el['link def_manage_app'],section=self.el_section).click(1)
        
        self.step.genStep("add the new tunnel group name")
        self.tree = DynaTree()  
        self.tree.select("%s (%s)" % (self.app['mgmt_addr'], self.app['name'].upper()))
        self.page.be.checkbox(ui_name=self.name,section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel'],ignore_hidden=True).xpath).set(True)
        self.page.be.button(ui_name=self.page.el['button apply'],section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel']).xpath).click(1)
        
        self.page.be.button(ui_name=self.page.el['button apply'],section=self.page.be.icon(attr=self.page.el['icon apply_dialog'],ignore_hidden=True).xpath).click(1)

        self.step.genStep("compare with restapi and uielement")
        
        man_get_list = []
        rest_get = self.report.manageparseRest()
        for key,d in list(rest_get.items()):
            man_get_list.append([key,"".join(d)])
        ui_get_data = self.page.tb.data(columns=[self.page.el['table def_tunnel_pre'],self.page.el['table def_app_host']])
       
        self.step.genInfo("restapi data: %s, ui data is : %s" %(man_get_list,ui_get_data))
        assert_true(assertRecordsEqual(man_get_list, ui_get_data))
        
        
        self.step.genStep("remove the data and select all of the appliance")
        self.page.be.checkbox(ui_name=self.name,section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel'],ignore_hidden=True).xpath,num=2).set(True)
        
        self.remove_ch = [['Remove'+' ' +self.name]]
        self.table_data = self.page.tb.data(columns = self.page.el['table def_tunnel_ch'])
        self.step.genInfo("Remove page: %s table data: %s" %(self.remove_ch,self.table_data))
        assert_true(assertRecordsEqual(self.remove_ch,self.table_data))
        
        self.page.be.button(ui_name=self.page.el['button apply'],section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel']).xpath).click(1)
        self.page.be.button(ui_name=self.page.el['button apply'],section=self.page.be.icon(attr=self.page.el['icon apply_dialog'],ignore_hidden=True).xpath).click(1)

        self.step.genStep("compare with restapi and uielement")
        re_data = ['']
        rest_remove_get = self.report.manageparseRest()
        assert_false(dict(rest_remove_get[self.name]))
        
        self.step.genInfo("restapi data: %s" %rest_remove_get)
        ui_remove_data = self.page.tb.data(columns=self.page.el['table def_tunnel_pre'])
        
        self.step.genInfo("restapi data: %s, ui data is : %s" %([re_data],ui_remove_data))
        assert_true(assertRecordsEqual([re_data], ui_remove_data))
        
        self.step.genStep("apply again and select all of the tree")
        self.tl = self.page.be.el['gms_tree']
        self.tree.select(self.tl["link tree_root"])
        
        self.page.be.checkbox(ui_name=self.name,section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel'],ignore_hidden=True).xpath).set(True)
        
        self.page.be.button(ui_name=self.page.el['button apply'],section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel']).xpath).click(1)
        self.page.be.button(ui_name=self.page.el['button apply'],section=self.page.be.icon(attr=self.page.el['icon apply_dialog'],ignore_hidden=True).xpath).click(1)

        self.step.genStep("compare with restapi and uielement")
        app_list = []
        apply_set_get = self.report.manageparseRest()
        for key,d in list(apply_set_get.items()):
            for j in d:
                app_list.append([key,j])
        ui_apply_set = self.page.tb.data(columns=[self.page.el['table def_tunnel_pre'],self.page.el['table def_app_host']])
        
        self.step.genInfo("restapi data: %s, ui data is : %s" %(app_list,ui_apply_set))
        assert_true(assertRecordsEqual(app_list,ui_apply_set))
        
    def tearDown(self):
        try:
            gmsrest = GmsRest()
            gmsrest.removeApplyTunnelGroups()
            gmsrest.delTunnelGroups()
            Logout().logout()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()   
        
